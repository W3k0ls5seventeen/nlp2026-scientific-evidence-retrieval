"""BM25, exact cosine search and reciprocal rank fusion. Each rank starts at one."""
from collections import Counter, defaultdict
from math import log1p
import re
from time import perf_counter

from index_corpus import corpus, encoder, matrix
from assets import check
import numpy as np

WORDS = re.compile(r"\d+(?:\.\d+)+|[^\W_]+")
K1, B = 1.2, 0.75
DEFAULT_C, DEFAULT_DEPTH = 60, 100


def tokenize(text):
    return WORDS.findall(text.lower())


def best(scores, k):
    return sorted(scores, key=lambda doc: (-scores[doc], doc))[:k]


class BM25:
    def __init__(self, docs):
        counts = {i: Counter(tokenize(" ".join(fields))) for i, fields in docs.items()}
        n = len(counts)
        avg = sum(x.total() for x in counts.values()) / n
        self.postings = defaultdict(list)
        freq = Counter(term for row in counts.values() for term in row)
        for doc, row in counts.items():
            length_term = K1 * (1 - B + B * row.total() / avg)
            for term, tf in row.items():
                df = freq[term]
                idf = log1p((n - df + .5) / (df + .5))
                value = idf * (K1 + 1) * tf / (length_term + tf)
                self.postings[term].append((doc, value))

    def scores(self, query):
        out = defaultdict(float)
        for term in dict.fromkeys(tokenize(query)):
            for doc, contribution in self.postings.get(term, ()):
                out[doc] += contribution
        return out


def fuse(lexical, dense, c=DEFAULT_C, depth=DEFAULT_DEPTH):
    scores = defaultdict(float)
    for ranking in (lexical, dense):
        for r, doc in enumerate(ranking[:depth], start=1):
            scores[doc] += 1 / (c + r)
    return scores


class Retriever:
    def __init__(self):
        check()
        self.docs = corpus()
        self.ids = list(self.docs)
        begin = perf_counter()
        self.lexical = BM25(self.docs)
        self.index_time = perf_counter() - begin
        self.matrix = matrix(self.docs)
        self.model = encoder()

    def search(self, query):
        query = query.strip()
        if not tokenize(query):
            raise ValueError("Enter a claim containing words or numbers.")
        if len(query) > 1200:
            raise ValueError("Shorten your claim to 1,200 characters or fewer.")
        t0 = perf_counter()
        lexical = self.lexical.scores(query)
        lex = best(lexical, 100)
        t1 = perf_counter()
        q = self.model.encode([query], normalize_embeddings=True,
                              show_progress_bar=False)[0]
        sim = self.matrix @ q
        order = np.lexsort((self.ids, -sim))[:100]
        dense = {self.ids[i]: float(sim[i]) for i in order}
        sem = list(dense)
        t2 = perf_counter()
        hybrid = fuse(lex, sem)
        rankings = {"BM25": lex, "MiniLM": sem, "RRF": best(hybrid, 100)}
        t3 = perf_counter()
        times = dict(BM25=(t1-t0)*1000, MiniLM=(t2-t1)*1000, RRF=(t3-t0)*1000)
        return rankings, times, dict(BM25=lexical, MiniLM=dense, RRF=hybrid)
