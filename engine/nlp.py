"""Sentence splitting + relational claim extraction (subject VERB object [+/-])."""
import re

_sent = re.compile(r"(?<=[.!?])\s+")

# polarity: + raise/promote, - lower/inhibit, 0 association only
DIRECTION = {
    "+": ["increases", "increase", "increased", "elevates", "elevate", "elevated",
          "promotes", "promote", "promoted", "enhances", "enhance", "enhanced",
          "drives", "drive", "driven", "induces", "induce", "induced", "causes",
          "cause", "caused", "lead to", "leads to", "led to", "contribute to",
          "contributes to", "aggravates", "aggravate", "exacerbates", "exacerbate",
          "accelerates", "accelerate", "upregulates", "upregulate", "activates",
          "activate", "mediates", "mediate", "requires", "require", "triggers",
          "trigger", "triggered", "worsens", "worsen", "gives rise to",
          "underlies", "underlie", "modulates", "modulate", "regulates", "regulate",
          "potentiates", "potentiate", "results in", "result in", "resulted in",
          "elicits", "elicit", "provokes", "provoke", "amplifies", "amplify",
          "sustains", "sustain", "fuels", "fuel", "drives the", "affects", "affect",
          "predisposes to", "sensitizes", "increases the risk of"],
    "-": ["decreases", "decrease", "decreased", "reduces", "reduce", "reduced",
          "inhibits", "inhibit", "inhibited", "impairs", "impair", "impaired",
          "attenuates", "attenuate", "attenuated", "suppresses", "suppress",
          "suppressed", "prevents", "prevent", "prevented", "protects", "protect",
          "protected", "lowers", "lower", "lowered", "mitigates", "mitigate",
          "downregulates", "downregulate", "blocks", "block", "blocked", "clears",
          "clear", "cleared", "abolishes", "abolish", "rescues", "rescue",
          "restores", "restore", "alleviates", "alleviate", "damages", "damage",
          "disrupts", "disrupt", "degrades", "degrade",
          "abrogates", "abrogate", "dampens", "dampen", "blunts", "blunt",
          "curtails", "curtail", "limits", "limit", "counteracts", "counteract",
          "neutralizes", "neutralize", "depletes", "deplete", "destabilizes",
          "destabilize", "exhausts", "exhaust", "reverses", "reverse",
          "reduces the risk of", "impairs the"],
    "0": ["associate", "associated", "associates", "association", "correlate",
          "correlated", "correlates", "correlation", "link", "linked", "links",
          "relate", "related", "relates", "connect", "connected", "predicts",
          "predict", "predictor", "marker", "biomarker", "co-occur",
          "involves", "involve", "exhibits", "exhibit", "displays", "display",
          "shows", "accompanies", "accompany", "precedes", "precede",
          "reflects", "reflect", "indicates", "indicate", "is associated with",
          "are associated with", "was associated with", "were associated with"],
}
VERB2POL = {w: pol for pol, words in DIRECTION.items() for w in words}
VERB_RE = re.compile(
    r"\b(" + "|".join(sorted(map(re.escape, VERB2POL), key=len, reverse=True)) + r")\b",
    re.I)

WINDOW = 90  # max chars between a verb and the entities it binds


def sentences(text):
    text = text.replace("\r", " ").replace("\n", " ")
    text = re.sub(r"[ \t]+", " ", text)
    out = []
    for chunk in _sent.split(text):
        c = re.sub(r"^#+\s*", "", chunk.strip())
        c = re.sub(r"^\d+\.\s*", "", c)
        if 40 <= len(c) <= 600:
            out.append(c)
    return out


def phrase_positions(sentence, entity):
    return [m.start() for m in
            re.finditer(r"(?<![a-z])" + re.escape(entity) + r"(?![a-z])",
                        sentence, re.I)]


def extract_claims(sentence, entities):
    """Verb-anchored relations: each directional verb binds the nearest entity to its
    left (subject) and nearest entity to its right (object) within WINDOW chars.

    This is distant-supervision-style extraction — it yields far more usable claims
    than requiring two entities to be adjacent with a verb wedged between them.
    Returns a list of (subj, obj, verb, polarity).
    """
    positions = []
    for e in entities:
        for p in phrase_positions(sentence, e):
            positions.append((p, e))
    if len(positions) < 2:
        return []
    positions.sort()
    claims, seen = [], set()
    for m in VERB_RE.finditer(sentence):
        v = m.group(1).lower()
        pol = VERB2POL.get(v, "0")
        vs, ve = m.start(), m.end()
        left = [(p, e) for (p, e) in positions
                if p + len(e) <= vs and (vs - (p + len(e))) <= WINDOW]
        right = [(p, e) for (p, e) in positions
                 if p >= ve and (p - ve) <= WINDOW]
        if not left or not right:
            continue
        # Prefer a multi-word concept (more specific) over a bare unigram when both
        # sit in the window; tie-break by proximity to the verb.
        lp = [(p, e) for (p, e) in left if " " in e] or left
        rp = [(p, e) for (p, e) in right if " " in e] or right
        subj = max(lp, key=lambda pe: pe[0] + len(pe[1]))[1]
        obj = min(rp, key=lambda pe: pe[0])[1]
        if subj == obj:
            continue
        key = (subj, obj, pol)
        if key in seen:
            continue
        seen.add(key)
        claims.append((subj, obj, v, pol))
    return claims
