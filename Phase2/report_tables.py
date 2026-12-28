"""Tables for the English midterm report."""
import json

from layout import DATA, cases, results

WINDOWS = json.loads((DATA / "window_summary.json").read_text(encoding="utf-8"))


def comparison():
    labels = ["Method", "Hits", "nDCG@10", "Recall@10", "MRR@10", "Median time", "P95 time"]
    rows = [labels]
    for method in ("BM25", "MiniLM", "RRF"):
        r = results[method]
        rows.append([method, r["hit10"], *[f"{r[k]:.4f}" for k in ("ndcg10", "recall10", "mrr10")],
                     f"{r['median_ms']:.2f} ms", f"{r['p95_ms']:.2f} ms"])
    return rows


def examples():
    labels = ["Query and topic", "Paper ID", "BM25 rank", "MiniLM rank", "RRF rank"]
    rows = [labels]
    for qid, topic in (("1387", "eRNAs"), ("1156", "DESMOND")):
        case = cases["cases"][qid]
        rows.append([f"{qid}    {topic}", case["doc"],
                     *[case["ranks"][m] for m in ("BM25", "MiniLM", "RRF")]])
    return rows


def windows():
    labels = ["MiniLM input", "MiniLM nDCG", "MiniLM recall", "RRF nDCG", "RRF recall"]
    rows = [labels]
    inputs = ("Beginning only", "Beginning and end")
    for label, run in zip(inputs, (results, WINDOWS)):
        rows.append([label, *[f"{run[method][metric]:.4f}" for method in ("MiniLM", "RRF")
                              for metric in ("ndcg10", "recall10")]])
    return rows
