"""Tables for the two language editions of the midterm report."""
import json

from layout import DATA, cases, results

WINDOWS = json.loads((DATA / "window_summary.json").read_text(encoding="utf-8"))


def comparison(zh=False):
    labels = (["方法", "命中数", "nDCG@10", "Recall@10", "MRR@10", "耗时中位数", "P95 耗时"]
              if zh else ["Method", "Hits", "nDCG@10", "Recall@10", "MRR@10", "Median time", "P95 time"])
    rows = [labels]
    for method in ("BM25", "MiniLM", "RRF"):
        r = results[method]
        rows.append([method, r["hit10"], *[f"{r[k]:.4f}" for k in ("ndcg10", "recall10", "mrr10")],
                     f"{r['median_ms']:.2f} ms", f"{r['p95_ms']:.2f} ms"])
    return rows


def examples(zh=False):
    labels = (["查询编号与主题", "相关论文编号", "BM25 排名", "MiniLM 排名", "RRF 排名"]
              if zh else ["Query and topic", "Paper ID", "BM25 rank", "MiniLM rank", "RRF rank"])
    rows = [labels]
    for qid, topic in (("1387", "eRNAs"), ("1156", "DESMOND")):
        case = cases["cases"][qid]
        rows.append([f"{qid}    {topic}", case["doc"],
                     *[case["ranks"][m] for m in ("BM25", "MiniLM", "RRF")]])
    return rows


def windows(zh=False):
    labels = (["MiniLM 读取范围", "MiniLM nDCG", "MiniLM 召回率", "RRF nDCG", "RRF 召回率"]
              if zh else ["MiniLM input", "MiniLM nDCG", "MiniLM recall", "RRF nDCG", "RRF recall"])
    rows = [labels]
    inputs = ("只读开头", "分开读首尾") if zh else ("Beginning only", "Beginning and end")
    for label, run in zip(inputs, (results, WINDOWS)):
        rows.append([label, *[f"{run[method][metric]:.4f}" for method in ("MiniLM", "RRF")
                              for metric in ("ndcg10", "recall10")]])
    return rows
