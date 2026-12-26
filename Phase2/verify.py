"""Independently replay ranks and metrics. No model, network or test labels required."""
import json
import math
from collections import Counter
from statistics import mean
from evaluate import development, METHODS, RESULTS
from index_corpus import corpus
from retrieval import BM25, best, fuse, tokenize


def check_components():
    idx = BM25({"a": ("", "x x"), "b": ("", "y y")})
    assert math.isclose(idx.scores("x")["a"], math.log(2)*2*2.2/3.2)
    assert not idx.scores("unknown")
    assert tokenize("Not 2.5%") == ["not", "2.5"]
    assert best({"b":1, "a":1}, 2) == ["a","b"]
    assert fuse(["a","b"], ["b","c"], 1, 2) == {"a":.5, "b":1/3+.5, "c":1/3}


def recompute(order, labels):
    hits = [int(doc in labels) for doc in order]
    ideal = [1] * len(labels)
    def dcg(vals):
        return sum(v/math.log2(i+2) for i, v in enumerate(vals[:10]))
    return dict(ndcg10=dcg(hits)/dcg(ideal), recall10=sum(hits[:10])/len(labels),
                mrr10=1/(1+hits.index(1)) if 1 in hits[:10] else 0,
                recall100=sum(hits[:100])/len(labels))


def combine(orders, c, depth):
    ranks = [{d: i for i,d in enumerate(orders[m][:depth], 1)} for m in METHODS[:2]]
    docs = set().union(*ranks)
    return sorted(docs, key=lambda d: (-sum(1/(c+r[d]) for r in ranks if d in r),d))[:100]


def main():
    check_components()
    docs = corpus()
    queries, pool = development()
    rows = [json.loads(s) for s in (RESULTS / "dev.jsonl").read_text().splitlines()]
    data = json.loads((RESULTS / "summary.json").read_text())
    assert len(queries) == len(rows) == data["run"]["sample"]
    assert pool == data["run"]["train_queries"]
    assert len(docs) == data["run"]["documents"]
    groups = Counter()
    for row, (qid, _, labels) in zip(rows, queries, strict=True):
        assert row["qid"] == qid and set(row["relevant"]) == labels
        ranks = row["rankings"]
        assert ranks["RRF"] == combine(ranks, data["run"]["c"], data["run"]["depth"])
        for m in METHODS:
            assert len(ranks[m]) == len(set(ranks[m])) <= 100 and set(ranks[m]) <= docs.keys()
            for k, val in recompute(ranks[m], labels).items():
                assert math.isclose(val, row["metrics"][m][k])
        group = "+".join(m for m in METHODS if labels.intersection(ranks[m][:10])) or "none"
        assert qid in data["top10_groups"][group]
        groups[group] += 1
    for m in METHODS:
        for k in rows[0]["metrics"][m]:
            assert math.isclose(mean(r["metrics"][m][k] for r in rows), data["results"][m][k])
        assert sum(bool(r["metrics"][m]["recall10"]) for r in rows) == data["results"][m]["hit10"]
    for trial in data["sensitivity"]:
        scores = [recompute(combine(r["rankings"],trial["c"],trial["depth"]), r["relevant"])["ndcg10"]
                  for r in rows]
        assert math.isclose(mean(scores), trial["ndcg10"])
    windows = [json.loads(line) for line in (RESULTS/"window_check.jsonl").read_text().splitlines()]
    results = json.loads((RESULTS/"window_summary.json").read_text())
    for r, w in zip(rows, windows, strict=True):
        assert r["qid"] == w["qid"]
        assert len(set(w["MiniLM"])) == 100 and set(w["MiniLM"]) <= docs.keys()
        assert w["RRF"] == combine({"BM25":r["rankings"]["BM25"], "MiniLM":w["MiniLM"]},60,100)
    for m in ("MiniLM","RRF"):
        for metric in ("ndcg10","recall10"):
            values = [recompute(w[m], r["relevant"])[metric] for r,w in zip(rows,windows)]
            assert math.isclose(mean(values),results[m][metric])
    print("Verified the additional 400 window rankings and scores.")
    print(f"Verified {len(rows)} training-split queries, {len(rows)*3} rankings and all fusion trials.")
    print("Top-10 hit groups", dict(groups))


if __name__ == "__main__":
    main()
