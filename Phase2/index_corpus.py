"""Build the normalized MiniLM matrix once. Cache rows follow corpus.jsonl order."""
import json
import os
from time import perf_counter
from zipfile import ZipFile

os.environ["HF_HUB_OFFLINE"] = "1"
os.environ["TOKENIZERS_PARALLELISM"] = "false"
os.environ["OPENBLAS_NUM_THREADS"] = "1"
import numpy as np
from assets import CORPUS, DATA, MODEL, REVISION, check, digest

CACHE = DATA / "embeddings.npy"
INFO = DATA / "index.json"
THREADS = 6
LIMIT = 256


def corpus():
    with ZipFile(CORPUS) as z, z.open("scifact/corpus.jsonl") as f:
        rows = [json.loads(line) for line in f]
    docs = {d["_id"]: (d["title"].strip(), d["text"].strip()) for d in rows}
    if len(docs) != len(rows) or len(rows) != 5183:
        raise ValueError("Unexpected or duplicate document IDs")
    return docs


def encoder():
    import torch
    torch.set_num_threads(THREADS)
    from sentence_transformers import SentenceTransformer
    model = SentenceTransformer(str(MODEL), device="cpu", local_files_only=True)
    assert model.max_seq_length == LIMIT
    return model


def matrix(docs):
    info = json.loads(INFO.read_text())
    if (info["revision"] != REVISION or list(docs) != info["doc_ids"]
            or info["corpus_sha256"] != digest(CORPUS) or info["sha256"] != digest(CACHE)):
        raise ValueError("Stale cache. Rebuild with index_corpus.py")
    vecs = np.load(CACHE, allow_pickle=False)
    assert vecs.shape == (len(docs), 384)
    np.testing.assert_allclose(np.linalg.norm(vecs, axis=1), 1, atol=1e-5)
    return vecs


def main():
    check()
    docs = corpus()
    print("Loading local MiniLM", flush=True)
    model = encoder()
    start = perf_counter()
    texts = [" ".join(fields) for fields in docs.values()]
    lengths = [len(ids) for ids in model.tokenizer(texts, truncation=False,
               verbose=False, padding=False)["input_ids"]]
    vecs = model.encode(texts, batch_size=16, normalize_embeddings=True, show_progress_bar=False)
    np.save(CACHE, vecs, allow_pickle=False)
    info = dict(revision=REVISION, corpus_sha256=digest(CORPUS), sha256=digest(CACHE),
                elapsed_s=perf_counter()-start, bytes=CACHE.stat().st_size, limit=LIMIT,
                truncated=sum(n > LIMIT for n in lengths), threads=THREADS, batch_size=16)
    print(info, flush=True)
    INFO.write_text(json.dumps(dict(info, doc_ids=list(docs), token_lengths=lengths)))
    matrix(docs)


if __name__ == "__main__":
    main()
