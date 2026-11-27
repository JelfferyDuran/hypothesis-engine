import hashlib
import os
import re

from .clean import clean_text

_PMID_RE = re.compile(r"(\d{6,9})")


def _dedupe_key(fp, text):
    """Key a document by PMID from its filename, else by content hash."""
    m = _PMID_RE.search(os.path.splitext(os.path.basename(fp))[0])
    return "pmid:" + m.group(1) if m else "sha1:" + hashlib.sha1(
        text.encode("utf-8", "replace")).hexdigest()


def load_corpus(path, clean=True):
    """Load .md/.txt/.jsonl docs from a dir (or single file) into [{id,path,text}].

    Duplicates collapse first: one PMID fetched under several query labels (or
    the same file twice) counts once, longest text wins. A corpus that silently
    double-counts a paper inflates every support/confidence number downstream.
    """
    if os.path.isfile(path):
        files = [path]
    else:
        files = [os.path.join(path, f) for f in sorted(os.listdir(path))
                 if f.lower().endswith((".md", ".txt", ".jsonl"))]
    best = {}
    for fp in files:
        with open(fp, encoding="utf-8", errors="replace") as f:
            raw = f.read()
        text = clean_text(raw) if clean else raw
        key = _dedupe_key(fp, text)
        if key not in best or len(text) > len(best[key][2]):
            best[key] = (fp, raw, text)
    docs = []
    for fp, _raw, text in sorted(best.values()):
        docs.append({"id": os.path.splitext(os.path.basename(fp))[0],
                     "path": fp, "text": text})
    return docs
