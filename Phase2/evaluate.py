"""Run only the development experiment and save the evidence behind each number."""
import csv
from collections import defaultdict
from importlib.metadata import version
from io import TextIOWrapper
from itertools import product
import json
from math import log2
import platform
import random
from zipfile import ZipFile
from assets import CORPUS, HERE
from index_corpus import INFO, LIMIT
from retrieval import Retriever, best, fuse, K1, B, DEFAULT_C, DEFAULT_DEPTH
import numpy as np

RESULTS = HERE / "results"
SEED, SIZE = 42, 200
METHODS = ("BM25", "MiniLM", "RRF")
GRID = list(product((20, 60, 100), (50, 100)))


def development():
    rel = defaultdict(set)
    with ZipFile(CORPUS) as z:
        with z.open("scifact/qrels/train.tsv") as f:
            for r in csv.DictReader(TextIOWrapper(f, "utf8"), delimiter="\t"):
                if int(r["score"]) > 0:
                    rel[r["query-id"]].add(r["corpus-id"])
        ids = random.Random(SEED).sample(sorted(rel, key=int), SIZE)
        selected = set(ids)
        with z.open("scifact/queries.jsonl") as f:
            texts = {r["_id"]: r["text"] for r in map(json.loads, f) if r["_id"] in selected}
    assert len(texts) == SIZE
    return [(i, texts[i], rel[i]) for i in ids], len(rel)


def measures(order, relevant):
    positions = [i for i, doc in enumerate(order[:100], 1) if doc in relevant]
    top = [r for r in positions if r <= 10]
    gain = sum(1/log2(r+1) for r in top)
    ideal = sum(1/log2(r+1) for r in range(1, min(10, len(relevant))+1))
    return dict(ndcg10=gain/ideal, recall10=len(top)/len(relevant),
                mrr10=1/top[0] if top else 0, recall100=len(positions)/len(relevant))


def summarize(rows):
    summary = {}
    for method in METHODS:
        stats = [r["metrics"][method] for r in rows]
        ms = [r["ms"][method] for r in rows]
        summary[method] = {k: float(np.mean([m[k] for m in stats])) for k in stats[0]}
        summary[method].update(median_ms=float(np.median(ms)), p95_ms=float(np.percentile(ms, 95)),
                               hit10=sum(m["recall10"] > 0 for m in stats))
    return summary


def diagnostics(rows):
    groups = defaultdict(list)
    for r in rows:
        types = [k for k in METHODS if r["metrics"][k]["recall10"] > 0]
        groups["+".join(types) or "none"].append(r["qid"])
    sensitivity = []
    for c, depth in GRID:
        values = []
        for r in rows:
            rank = r["rankings"]
            order = best(fuse(rank["BM25"], rank["MiniLM"], c, depth), 100)
            values.append(measures(order, r["relevant"])["ndcg10"])
        sensitivity.append(dict(c=c, depth=depth, ndcg10=float(np.mean(values))))
    rng = np.random.default_rng(SEED)
    idx = rng.integers(len(rows), size=(1000, len(rows)))
    intervals = {}
    for m in METHODS[:2]:
        d = np.array([r["metrics"]["RRF"]["ndcg10"]-r["metrics"][m]["ndcg10"] for r in rows])
        intervals[m] = dict(delta=float(d.mean()), ci95=np.percentile(d[idx].mean(axis=1), [2.5,97.5]).tolist(),
                            wins=int((d>0).sum()), losses=int((d<0).sum()), ties=int((d==0).sum()))
    return dict(top10_groups=groups, sensitivity=sensitivity, paired_ndcg10=intervals)


def main():
    queries, pool = development()
    engine = Retriever()
    assert all(rel <= engine.docs.keys() for _, _, rel in queries)
    index = json.loads(INFO.read_text())
    meta = {k: v for k, v in index.items() if k not in ("doc_ids", "token_lengths")}
    meta.update(python=platform.python_version(), system=platform.platform(),
                packages={pkg: version(pkg) for pkg in ("numpy","sentence-transformers","torch","transformers")},
                documents=len(engine.docs), train_queries=pool, seed=SEED, sample=SIZE,
                positive_pairs=sum(len(rel) for _, _, rel in queries), bm25_build_s=engine.index_time,
                k1=K1, b=B, c=DEFAULT_C, depth=DEFAULT_DEPTH)
    rows = []
    for _, query, _ in queries[:5]:
        engine.search(query)
    for i, (qid, text, rel) in enumerate(queries):
        ranks, ms, _ = engine.search(text)
        rows.append(dict(qid=qid, relevant=sorted(rel), rankings=ranks, ms=ms,
                         metrics={m: measures(ranks[m], rel) for m in METHODS}))
        if (i+1) % 50 == 0:
            print(f"{i+1} development queries complete", flush=True)
    meta["truncated_queries"] = sum(len(engine.model.tokenizer(q)["input_ids"]) > LIMIT
                                    for _, q, _ in queries)
    summary = dict(run=meta, results=summarize(rows), **diagnostics(rows))
    RESULTS.mkdir(exist_ok=True)
    (RESULTS / "dev.jsonl").write_text("".join(json.dumps(r)+"\n" for r in rows), encoding="utf8")
    (RESULTS / "summary.json").write_text(json.dumps(summary, indent=2)+"\n", encoding="utf8")
    print(json.dumps(summary["results"], indent=2))


if __name__ == "__main__":
    main()
