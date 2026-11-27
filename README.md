# Hypothesis Engine — corpus-driven, falsifiable research leads

A small, dependency-free engine that reads a corpus of documents and emits **ranked,
falsifiable hypotheses** — each with the evidence that supports it, a confidence score,
and the experiment that would kill it.

Built as a working answer to a simple question: *can a machine read a literature and tell
you what is worth testing next?* That is the core claim behind ROSA2018 / causal-AI
disease-state intelligence, and this is a from-scratch, auditable implementation of the
same idea at demo scale.

---

## What it does

```
corpus/*.txt|.md  ->  clean  ->  BM25 index  ->  claim extraction  ->  entity-pair
                  ->  scoring  ->  evidence graph  ->  report (md / json / html)
```

1. **Clean** — strips web-extract chrome, truncation footers, affiliation/address lines,
   boilerplate and superscript markers before any NLP sees the text.
2. **Index** — a pure-stdlib BM25 index (no numpy, no llm, no network).
3. **Extract claims** — verb-anchored, windowed claim extraction. A sentence is a claim
   when two concepts flank a directional verb (`promotes`, `suppresses`, `drives`,
   `impairs`, `is associated with`, ...), with polarity from the verb class.
4. **Synthesize** — concept pairs co-occurring across documents become candidate
   hypotheses, typed by the direction of the evidence:
   * `causal` — one or more directional statements, net polarity
   * `contested` — both raising and lowering claims in the literature (highest value: an
     active disagreement is the most concrete thing to go resolve)
   * `gap` — two central concepts that never co-occur (unexplored terrain)
   * `association` — co-mention with no directional claim yet
5. **Score** and rank by research value.
6. **Report** — ranked markdown, machine-readable JSON, an evidence graph, an HTML board.

## Scoring

```
confidence      = 0.55*evidence_mass + 0.25*explicitness + 0.20*directional_consistency
novelty         = f(corpus support)          # rarer = less explored
research_value  = (0.55*conf + 0.30*nov + TYPE_PRIOR[type]) * (1 - 0.55*hub)
TYPE_PRIOR      = {contested: 0.17, causal: 0.14, gap: 0.10, association: 0.0}
```

The `hub` term suppresses generic pairs built on corpus-saturating words (e.g. `account`,
`information`); bare co-occurrences additionally need corroboration in ≥3 documents.

## Corpora shipped

* `corpus/biomed/` — **73 unique PubMed abstracts** (Alzheimer's, tau, amyloid, microglia,
  neuroinflammation, APOE4, complement, autophagy), fetched key-free via NCBI E-utilities
  (`fetch_biomed.py`). Real PMIDs. Documents are keyed by PMID, so a paper fetched under
  several query labels counts once — 7 redundant fetches are excluded from the repo.
  (An earlier draft of this README said "80 abstracts"; the loader counts documents, not
  files, and the dedupe is why the number is 73.)
* `corpus/kfs/` — **6 legal texts** (FCRA §§1681i / 1681s-2 / 1681c, FDCPA §§1692e /
  1692g, CFPB credit-report basics). Included as a **domain-transfer control**: the same
  engine, zero domain tuning, on statutory prose instead of science.

## Results (actual run output)

**Biomedical — 73 docs, 60 entities, 14 hypotheses (3 contested · 11 causal, 204 edges):**

| # | type | hypothesis |
|---|------|-----------|
| H001 | contested | *the effect of "dysbiosis" on "microbial" is contested* |
| H002 | contested | *the effect of "amyloid-beta" on "memory" is contested* |
| H003 | contested | *the effect of "nervous system" on "neurodegenerative diseases" is contested* |
| H004 | causal | *"abeta" suppresses "memory"* |
| H005 | causal | *"autophagy" suppresses "hippocampal"* |

No `gap` hypothesis made the top 14 in this run; the type fires only when two central
concepts never co-occur anywhere in the corpus.

**Legal control — 6 docs, 43 entities, 14 hypotheses (13 association · 1 causal, 321 edges):**
statutory obligation prose yields co-occurrence structure (dispute ↔ notice, fair credit ↔
reporting act) but almost no directional claims — a clean, honest demonstration that the
engine separates *descriptive* text from *causal* text rather than manufacturing causality.

Both cards below are rendered directly from the run output (`make_card.py`, Pillow only):

![Biomedical result card](out/biomed/card.png)

![Legal-control result card](out/kfs/card.png)

## Run it

```bash
python run.py --corpus corpus/biomed --out out/biomed --top 14
python run.py --corpus corpus/kfs    --out out/kfs    --top 14
python fetch_biomed.py --per 6          # grow the PubMed corpus, key-free
```

Outputs in `out/<corpus>/`: `report.md`, `hypotheses.json` (bare ranked list),
`manifest.json`, `evidence_graph.json`, `dashboard.html`, `card.png`
(`python make_card.py` renders the shareable PNG result card from the real output —
Pillow only, no browser needed).

## Layout

```
engine/  clean.py  corpus.py  index.py  nlp.py  hypothesize.py  score.py  graph.py  report.py  run.py
make_card.py  fetch_biomed.py  README.md  LICENSE
```

Pure standard library. No API keys, no model calls, no external services.

## Honest limitations

* Hypotheses are **extractive** — they quote concepts already in the literature; the
  engine finds relations and ranks them, it does not invent new biology.
* No causal inference yet: the *causal* label means "the text asserts a direction", not
  "a confounder-adjusted estimate". Next step is DoWhy/EconML over the same claim graph.
* `TYPE_PRIOR` weights and the hub coefficient are judgement calls, not calibrated against
  a labelled benchmark.
* A 2-document corpus gap is a *candidate*, not a proof — absence of co-mention in a small
  corpus is weak evidence of absence in the field.

## Roadmap

1. Causal layer — DoWhy / EconML on structured claims (effect estimation, not just direction).
2. Evidence graph in Neo4j (or RDF/SPARQL) with provenance — doc, span, polarity per edge.
3. RAG with citations (Qdrant / pgvector) so every hypothesis links to retrievable passages.
4. Agentic expansion — propose *new* perturbations the corpus never states, then rank them.
