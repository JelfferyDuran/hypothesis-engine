"""Pure-stdlib BM25 retrieval so the engine runs anywhere, no deps."""
import math
import re

STOP = set("""a an the and or of to in for on with by as is are was were be been being
it its this that these those from at into than then there their they we our you your
he she his her not no nor but if while during also such can may might will would could
should have has had do does did which who whom whose how what when where why all any
both each few more most other some only own same so too very s t just don now also
than thus therefore however moreover furthermore within between among across under over
about above after before both either neither per via""".split())
_tok = re.compile(r"[a-z][a-z0-9\-]{1,}")


def tokenize(text):
    return [w for w in _tok.findall(text.lower()) if w not in STOP and len(w) > 2]


class BM25:
    def __init__(self, docs, k1=1.5, b=0.75):
        self.docs = docs
        self.k1, self.b = k1, b
        self.tokens = [tokenize(d["text"]) for d in docs]
        self.N = max(1, len(docs))
        self.avgdl = sum(len(t) for t in self.tokens) / self.N
        self.tf, self.df = [], {}
        for toks in self.tokens:
            c = {}
            for w in toks:
                c[w] = c.get(w, 0) + 1
            self.tf.append(c)
            for w in c:
                self.df[w] = self.df.get(w, 0) + 1
        self.idf = {w: math.log(1 + (self.N - df + 0.5) / (df + 0.5))
                    for w, df in self.df.items()}

    def score(self, query):
        q = tokenize(query)
        scores = [0.0] * self.N
        for w in q:
            if w not in self.idf:
                continue
            idf = self.idf[w]
            for i, c in enumerate(self.tf):
                f = c.get(w, 0)
                if not f:
                    continue
                dl = len(self.tokens[i])
                scores[i] += idf * (f * (self.k1 + 1)) / (
                    f + self.k1 * (1 - self.b + self.b * dl / self.avgdl))
        return scores

    def search(self, query, k=5):
        s = self.score(query)
        order = sorted(range(self.N), key=lambda i: s[i], reverse=True)[:k]
        return [(self.docs[i], round(s[i], 3)) for i in order if s[i] > 0]
