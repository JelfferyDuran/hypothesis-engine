"""Fetch real PubMed abstracts into corpus/biomed for the hypothesis-engine demo.

Uses NCBI E-utilities (no API key needed at this volume). Deterministic and
re-runnable: writes one .txt per PMID so the corpus is auditable and citable.

    python fetch_biomed.py            # grows corpus/biomed
    python fetch_biomed.py --per 4    # fewer per query
"""
import argparse
import json
import os
import re
import sys
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

EUTILS = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils"
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "corpus", "biomed")

# Queries span the axes the demo reasons over: amyloid/tau biology, neuroinflammation,
# genetics/risk, and the causal-inference framing AI Robotix uses (ROSA2018 lineage).
QUERIES = [
    "alzheimer disease neuroinflammation microglia",
    "amyloid beta aggregation toxicity hippocampus",
    "tau propagation prion-like spreading",
    "apoe4 alzheimer disease risk mechanism",
    "synaptic dysfunction amyloid beta",
    "complement system synapse elimination neurodegeneration",
    "gut microbiome neuroinflammation brain axis",
    "plasma biomarker alzheimer diagnosis",
    "neuroinflammation therapeutic target alzheimer",
    "mitochondrial dysfunction neurodegeneration amyloid",
]


def _get(url, tries=3):
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "hypothesis-engine/0.1 (demo)"})
            with urllib.request.urlopen(req, timeout=30) as r:
                return r.read().decode("utf-8", "replace")
        except Exception as e:  # transient NCBI hiccups / rate limits
            if i == tries - 1:
                raise
            time.sleep(1.5 * (i + 1))
            sys.stderr.write("retry %s: %s\n" % (i + 1, e))


def search(term, n=6):
    q = urllib.parse.quote(term)
    url = "%s/esearch.fcgi?db=pubmed&retmode=json&sort=relevance&retmax=%d&term=%s" % (EUTILS, n, q)
    return json.loads(_get(url))["esearchresult"]["idlist"]


def fetch(pmids):
    return _get("%s/efetch.fcgi?db=pubmed&retmode=xml&id=%s" % (EUTILS, ",".join(pmids)))


def _text(el):
    return re.sub(r"\s+", " ", "".join(el.itertext())).strip() if el is not None else ""


def parse(xml):
    out = []
    for art in ET.fromstring(xml).iter("PubmedArticle"):
        pmid = (art.findtext(".//PMID") or "").strip()
        title = _text(art.find(".//ArticleTitle"))
        body = " ".join(_text(a) for a in art.iter("AbstractText") if _text(a))
        year = art.findtext(".//JournalIssue/PubDate/Year") or art.findtext(
            ".//JournalIssue/PubDate/MedlineDate") or ""
        journal = _text(art.find(".//Journal/Title"))
        if pmid and len(body) > 400:
            out.append((pmid, year.strip(), journal, title, body))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--per", type=int, default=6, help="abstracts per query")
    args = ap.parse_args()
    os.makedirs(OUT, exist_ok=True)
    added = kept = 0
    for q in QUERIES:
        try:
            ids = search(q, args.per)
        except Exception as e:
            sys.stderr.write("search failed (%s): %s\n" % (q, e))
            continue
        if not ids:
            continue
        time.sleep(0.4)
        try:
            recs = parse(fetch(ids))
        except Exception as e:
            sys.stderr.write("fetch failed (%s): %s\n" % (q, e))
            continue
        for pmid, year, journal, title, body in recs:
            path = os.path.join(OUT, "pm_%s.txt" % pmid)
            if os.path.exists(path):
                kept += 1
                continue
            with open(path, "w", encoding="utf-8") as fh:
                fh.write("%s\n\nPMID: %s | %s | %s\n\n%s\n" % (title, pmid, year, journal, body))
            added += 1
        time.sleep(0.4)
    total = len([f for f in os.listdir(OUT) if f.endswith(".txt")])
    print("added=%d already-present=%d total=%d" % (added, kept, total))


if __name__ == "__main__":
    main()
