"""Synthesize hypotheses from relational claims + co-occurrence + gaps."""
import math
import re

from .nlp import sentences, phrase_positions, extract_claims, VERB2POL
from .score import confidence, novelty, research_value


def newpair():
    return {"docs": set(), "explicit": 0, "pos": 0, "neg": 0, "neu": 0,
            "dirs": {}, "snippets": []}


NOISE = set("""
chapter def definitions definition section subsection paragraph subparagraph
subsec title sec text source page pages height width http www com org gov edu html php
doi pmid journal vol volume suppl supp no author authors figure fig table et al ibid
na based used use uses using study studies result results showed shown show
significant significantly increased increased higher lower compared associated
united states america american board national federal general public private
which who whom whose this that these those there their they them then than
chapter concludes following pursuant provided subject except
including include includes collect collected also shall may must such
thereof herein hereby upon within without otherwise whether follows
association analysis analyses hypothesis hypotheses trial trials paper article
data human humans early become received reported report previous recent prior
imaging model models cohort assay datasets machine learning network networks
mice mouse rats rat pmcid pmc cns ratio axis positivity presence absence
excitatory vitro vivo potential strategies strategy observed reduces reduce
sept parts subchapter unless cannot authorities cfr pub note notes code unknown
days day provide item items set beginning overall total
present novel cause causes lead leads due approach approaches method methods
role effect effects evidence findings finding levels level total overall
first second third however thus therefore
""".split())


def _base(w):
    """Crude singularisation so 'agencies'/'agency' and 'genes'/'gene' collapse."""
    if w.endswith("ies") and len(w) > 4:
        return w[:-3] + "y"
    if w.endswith("ss"):
        return w
    if w.endswith("s") and len(w) > 3:
        return w[:-1]
    return w


STOP = set("""a an the of in on for with and or to from by as at into across during
this that these those is are was were be been being has have had do does did not no
we our their its it he she they them his her which who whom whose than then thus
can may might could should would will also such more less most many few both each
between within without among over under after before while when where why how all
any some very well using used use based study studies results result shows further
respectively however therefore""".split())

_TOK = re.compile(r"[A-Za-z][A-Za-z'-]+")


def mine_phrases(docs, min_count=3, max_phrases=34, min_docs=2):
    """Mine recurring multi-word candidate concepts (2-3 grams). Phrases such as
    'amyloid beta' or 'consumer report' carry far more signal than bare unigrams.
    A phrase must recur (min_count) and span more than one document (min_docs), and
    overlapping variants collapse to the strongest one so we don't emit duplicates."""
    ph, df = {}, {}
    for d in docs:
        toks = [t.lower() for t in _TOK.findall(d["text"])]
        seen = set()
        for n in (2, 3):
            for i in range(len(toks) - n + 1):
                g = toks[i:i + n]
                if any(w in STOP or w in NOISE or len(w) < 3 for w in g):
                    continue
                if g[0].endswith(("ly", "ed")) or g[-1].endswith(("ly", "ed")):
                    continue
                key = " ".join(g)
                ph[key] = ph.get(key, 0) + 1
                seen.add(key)
        for k in seen:
            df[k] = df.get(k, 0) + 1
    ranked = sorted(ph.items(), key=lambda x: (-x[1], -len(x[0])))
    keep = []
    for p, c in ranked:
        if c < min_count or df[p] < min_docs:
            continue
        if any(p != k and (p in k or k in p) for k in keep):
            continue
        keep.append(p)
        if len(keep) >= max_phrases:
            break
    return keep


def build_entities(index, docs, top_n=60, min_df=2, min_total=3):
    """Candidate concepts = recurring multi-word phrases + high-signal unigrams.
    Purely corpus-driven — no domain lexicon. Unigrams already covered by a chosen
    phrase are dropped so we don't emit near-duplicate hypotheses."""
    phrases = mine_phrases(docs)
    covered = {t for p in phrases for t in p.split()}
    scores = {}
    for w, idf in index.idf.items():
        df = index.df[w]
        if df < min_df or w in NOISE or w in VERB2POL or w in covered:
            continue
        if len(w) < 4 or w.endswith(("ly", "ed")):
            continue
        total = sum(c.get(w, 0) for c in index.tf)
        if total < min_total:
            continue
        scores[w] = idf * math.log(total + 1)
    best = {}
    for w, s in scores.items():
        b = _base(w)
        if b not in best or s > best[b][1]:
            best[b] = (w, s)
    ranked = sorted(best.values(), key=lambda x: -x[1])
    keep = phrases + [w for w, _ in ranked[:max(0, top_n - len(phrases))]]
    return keep


def build_pairs(docs, entities):
    pairs = {}
    doc_entities = {}
    for d in docs:
        text = d["text"]
        ents = [e for e in entities if phrase_positions(text, e)]
        doc_entities[d["id"]] = set(ents)
        el = sorted(set(ents))
        for i in range(len(el)):
            for j in range(i + 1, len(el)):
                pairs.setdefault((el[i], el[j]), newpair())["docs"].add(d["id"])
        for s in sentences(text):
            for (a, b, v, pol) in extract_claims(s, entities):
                key = tuple(sorted((a, b)))
                p = pairs.setdefault(key, newpair())
                p["docs"].add(d["id"])
                p["explicit"] += 1
                p["pos" if pol == "+" else "neg" if pol == "-" else "neu"] += 1
                p["dirs"][(a, b)] = p["dirs"].get((a, b), 0) + 1
                if len(p["snippets"]) < 3:
                    p["snippets"].append({"doc": d["id"], "polarity": pol,
                                          "subj": a, "obj": b, "verb": v,
                                          "sentence": s[:300]})
    return pairs, doc_entities


def _test_for(htype):
    return {
        "causal": "Perturb the subject (knock-down / over-express / dose) and measure the "
                  "object in a controlled assay; the claim fails if the effect is absent.",
        "contested": "Design a head-to-head experiment holding context constant; the "
                     "contested relation resolves to whichever direction replicates.",
        "association": "Run a controlled intervention on one side and measure the other; "
                       "an association with no effect on perturbation is confounded, not causal.",
        "gap": "There is no direct evidence yet — a first experiment here is high-value "
               "because it maps unexplored terrain.",
    }[htype]


def generate(pairs, docs, entities, doc_entities, top_gaps=6):
    hyp = []
    for key, p in pairs.items():
        a, b = key
        support = len(p["docs"])
        pos, neg, neu = p["pos"], p["neg"], p["neu"]
        directed = pos + neg
        if support < 2 and p["explicit"] == 0:
            continue
        # a bare co-occurrence needs corroboration; two-doc co-mentions are noise
        if directed == 0 and support < 3:
            continue
        if pos > 0 and neg > 0:
            htype = "contested"
            stmt = f'The effect of "{a}" on "{b}" is contested'
            rationale = f"{pos} raising vs {neg} lowering statement(s) across {support} source(s)."
        elif directed >= 1:
            htype = "causal"
            verb = "promotes" if pos > neg else "suppresses"
            stmt = f'"{a}" {verb} "{b}"'
            rationale = (f"{directed} directional statement(s) across {support} source(s); "
                         f"net polarity {'+' if pos > neg else '-'}.")
        else:
            htype = "association"
            stmt = f'"{a}" and "{b}" are co-reported (direction unknown)'
            rationale = f"Co-occur in {support} source(s) with no directional claim yet."
        conf = confidence(support, directed, pos, neg)
        nov = novelty(support)
        # hub penalty: entities that saturate the corpus (e.g. 'account', 'information')
        # produce generic pairs, so scale research value by how specific the pair is
        ndocs = max(1, len(doc_entities))
        dfa = sum(1 for es in doc_entities.values() if a in es)
        dfb = sum(1 for es in doc_entities.values() if b in es)
        hub = max(dfa, dfb) / ndocs
        rv = round(research_value(conf, nov, htype) * (1 - 0.55 * hub), 3)
        hyp.append({
            "id": f"H{len(hyp)+1:03d}", "type": htype,
            "subject": a, "object": b, "statement": stmt, "rationale": rationale,
            "support_docs": support, "explicit_claims": directed,
            "polarity": {"raise": pos, "lower": neg, "assoc": neu},
            "confidence": conf, "novelty": nov,
            "research_value": rv,
            "evidence": p["snippets"],
            "falsification_test": _test_for(htype),
        })

    # ---- gaps: central entities that never co-occur ----
    deg = {}
    for e in entities:
        deg[e] = sum(1 for did, es in doc_entities.items() if e in es)
    top = sorted(deg.items(), key=lambda x: -x[1])[:10]
    seen = set()
    for i in range(len(top)):
        for j in range(i + 1, len(top)):
            ea, eb = sorted((top[i][0], top[j][0]))
            if (ea, eb) in pairs or (ea, eb) in seen:
                continue
            seen.add((ea, eb))
            hyp.append({
                "id": f"H{len(hyp)+1:03d}", "type": "gap",
                "subject": ea, "object": eb,
                "statement": f'Unexplored link: "{ea}" x "{eb}"',
                "rationale": f"Both are central ({deg[ea]} / {deg[eb]} sources) yet never "
                             f"co-occur — no study connects them.",
                "support_docs": 0, "explicit_claims": 0,
                "polarity": {"raise": 0, "lower": 0, "assoc": 0},
                "confidence": 0.2, "novelty": 1.0,
                "research_value": research_value(0.2, 1.0, "gap"),
                "evidence": [], "falsification_test": _test_for("gap"),
            })
    base = [h for h in hyp if h["type"] != "gap"]
    gaps = [h for h in hyp if h["type"] == "gap"][:top_gaps]
    hyp = base + gaps
    hyp.sort(key=lambda h: (-h["research_value"], -h["confidence"]))
    for i, h in enumerate(hyp, 1):
        h["id"] = f"H{i:03d}"
    return hyp
