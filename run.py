"""End-to-end CLI: python run.py --corpus corpus/biomed --out out/biomed"""
import argparse
import json
import os

from engine.corpus import load_corpus
from engine.index import BM25
from engine.hypothesize import build_entities, build_pairs, generate
from engine.graph import build_graph
from engine.report import write_outputs


def run(corpus_path, out_dir, top=14):
    docs = load_corpus(corpus_path)
    if not docs:
        raise SystemExit(f"No documents found in {corpus_path}")
    index = BM25(docs)
    entities = build_entities(index, docs, top_n=60)
    pairs, doc_entities = build_pairs(docs, entities)
    hypotheses = generate(pairs, docs, entities, doc_entities)[:top]
    graph = build_graph(pairs, entities, doc_entities)
    corpus_name = os.path.basename(os.path.normpath(corpus_path))
    write_outputs(out_dir, corpus_name, docs, entities, hypotheses, graph)
    print(f"[{corpus_name}] docs={len(docs)} entities={len(entities)} "
          f"hypotheses={len(hypotheses)} edges={len(graph['edges'])} -> {out_dir}")
    for h in hypotheses[:5]:
        print(f"  {h['id']} [{h['type']:<11}] conf={h['confidence']:.2f} "
              f"rv={h['research_value']:.2f}  {h['statement']}")
    return hypotheses


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Hypothesis Engine")
    ap.add_argument("--corpus", default="corpus/biomed")
    ap.add_argument("--out", default="out/biomed")
    ap.add_argument("--top", type=int, default=14)
    a = ap.parse_args()
    run(a.corpus, a.out, a.top)
