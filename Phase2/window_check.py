"""Development-only diagnostic: add the last 254 content tokens to long documents."""
import json
from time import perf_counter
from assets import check, DATA
from evaluate import RESULTS, development, measures
from index_corpus import INFO, LIMIT, matrix, corpus, encoder
from retrieval import best, fuse
import numpy as np


def main():
    check()
    import torch
    docs = corpus()
    ids = list(docs)
    first = matrix(docs)
    model = encoder()
    meta = json.loads(INFO.read_text())
    tail_ids = [i for i,n in enumerate(meta["token_lengths"]) if n > LIMIT]
    # Preserve original WordPiece IDs, including word-internal pieces. Add CLS and SEP.
    tok = model.tokenizer
    encoded = tok([" ".join(docs[ids[i]]) for i in tail_ids], truncation=False,
                  verbose=False, padding=False, add_special_tokens=False)["input_ids"]
    suffix = [[tok.cls_token_id, *row[-(LIMIT-2):], tok.sep_token_id] for row in encoded]
    assert all(len(row) == LIMIT for row in suffix)
    chunks = []
    start = perf_counter()
    with torch.inference_mode():
        for i in range(0, len(suffix), 16):
            x = torch.tensor(suffix[i:i+16], dtype=torch.long)
            features = {"input_ids":x, "attention_mask":torch.ones_like(x),
                        "token_type_ids":torch.zeros_like(x)}
            chunks.append(model(features)["sentence_embedding"].cpu().numpy())
    last = np.concatenate(chunks)
    np.testing.assert_allclose(np.linalg.norm(last,axis=1),1,atol=1e-5)
    timing = perf_counter()-start
    np.save(DATA / "tails.npy",last,allow_pickle=False)
    rows = [json.loads(line) for line in (RESULTS / "dev.jsonl").read_text().splitlines()]
    queries,_ = development()
    out = []
    for row, (qid, text, labels) in zip(rows, queries, strict=True):
        assert row["qid"] == qid
        q = model.encode([text],normalize_embeddings=True,show_progress_bar=False)[0]
        sim = first @ q
        assert [ids[j] for j in np.lexsort((ids,-sim))[:100]] == row["rankings"]["MiniLM"]
        sim[tail_ids] = np.maximum(sim[tail_ids], last @ q)
        dense = [ids[j] for j in np.lexsort((ids,-sim))[:100]]
        hybrid = best(fuse(row["rankings"]["BM25"],dense),100)
        out.append(dict(qid=qid,MiniLM=dense,RRF=hybrid))
    report = dict(extra_vectors=len(last), seconds=timing,
                  middle_omitted=sum(n>2*(LIMIT-2)+2 for n in meta["token_lengths"]))
    for m in ["MiniLM","RRF"]:
        all_metrics = [measures(o[m],r["relevant"]) for r,o in zip(rows,out)]
        diff = np.array([v["ndcg10"]-r["metrics"][m]["ndcg10"] for v,r in zip(all_metrics,rows)])
        report[m] = dict(ndcg10=float(np.mean([v["ndcg10"] for v in all_metrics])),
                         recall10=float(np.mean([v["recall10"] for v in all_metrics])),
                         delta=float(diff.mean()),wins=int((diff>0).sum()), losses=int((diff<0).sum()),
                         ties=int((diff==0).sum()))
    (RESULTS/"window_check.jsonl").write_text("".join(json.dumps(r)+"\n" for r in out))
    (RESULTS/"window_summary.json").write_text(json.dumps(report,indent=2)+"\n")
    print(report)


if __name__ == "__main__":
    main()
