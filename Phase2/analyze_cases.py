"""Recreate the case and length diagnostics used in the milestone."""
import json
from evaluate import RESULTS, METHODS
from index_corpus import INFO

def analyze():
    info = json.loads(INFO.read_text())
    lengths = dict(zip(info["doc_ids"], info["token_lengths"], strict=True))
    rows = [json.loads(line) for line in (RESULTS / "dev.jsonl").read_text().splitlines()]
    output = {"single_positive": {}, "cases": {}}
    for truncated in (True, False):
        subset = [r for r in rows if len(r["relevant"]) == 1 and
                  (lengths[r["relevant"][0]] > info["limit"]) == truncated]
        hits = {m: sum(r["relevant"][0] in r["rankings"][m][:10] for r in subset)
                for m in METHODS}
        output["single_positive"]["truncated" if truncated else "full"] = dict(n=len(subset), hits=hits)
    for row in rows:
        if row["qid"] in {"1387", "1156", "469"}:
            doc, = row["relevant"]
            ranks = {m: row["rankings"][m].index(doc)+1 for m in METHODS}
            output["cases"][row["qid"]] = dict(doc=doc, ranks=ranks)
    return output


if __name__ == "__main__":
    data = json.dumps(analyze(), indent=2)
    print(data)
    (RESULTS / "cases.json").write_text(data+"\n")
