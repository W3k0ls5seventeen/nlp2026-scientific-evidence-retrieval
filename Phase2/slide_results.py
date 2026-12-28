"""Summarize the saved development rankings for the five progress slides.

Only the archived development run is needed. No test queries or model weights.
"""
from pathlib import Path
import json
from collections import Counter

ROOT = Path(__file__).resolve().parent / "results"
METHODS = ("BM25", "MiniLM", "RRF")
PAPER = "12584053"


def summarize():
    rows = [json.loads(line) for line in (ROOT / "dev.jsonl").read_text().splitlines()]
    meta = json.loads((ROOT / "summary.json").read_text())
    c = meta["run"]["c"]
    by_id = {row["qid"]: row for row in rows}
    assert len(rows) == len(by_id) == meta["run"]["sample"] == 200

    # Count each query at most once, even if it has several relevant papers.
    def hit(row, method, k):
        return bool(set(row["relevant"]).intersection(row["rankings"][method][:k]))

    counts = {m: [sum(hit(row, m, k) for row in rows) for k in range(1, 11)]
              for m in METHODS}
    for method in METHODS:
        assert counts[method][-1] == meta["results"][method]["hit10"]
    misses = [row for row in rows if not hit(row, "RRF", 10)]
    recovered = Counter(tuple(m for m in METHODS[:2] if hit(r, m, 10)) for r in misses)
    # The talk uses disjoint groups, so check before describing them as such.
    assert not recovered[("BM25", "MiniLM")]

    examples = {}
    for qid in ("1158", "1156"):
        row = by_id[qid]
        assert row["relevant"] == [PAPER]
        rankings = row["rankings"]
        positions = [{doc: i for i, doc in enumerate(rankings[m][:meta["run"]["depth"]], 1)}
                     for m in METHODS[:2]]

        def score(doc):
            return sum(1 / (c + ranks[doc]) for ranks in positions if doc in ranks)

        ranks = [rankings[m].index(PAPER) + 1 for m in METHODS]
        tenth = rankings["RRF"][9]
        assert (score(PAPER) >= score(tenth)) == (ranks[2] <= 10)
        examples[qid] = dict(ranks=ranks, score=score(PAPER), cutoff=score(tenth))
    return dict(counts=counts, examples=examples, missed=len(misses),
                found_by_bm25=recovered[("BM25",)], found_by_minilm=recovered[("MiniLM",)],
                still_missing=recovered[()])


if __name__ == "__main__":
    print(json.dumps(summarize(), indent=2))
