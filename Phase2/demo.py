"""Local-only SciFact inspector. Start from the project directory with python Phase2/demo.py."""
import argparse
from http.server import HTTPServer, BaseHTTPRequestHandler
import json
from pathlib import Path

from evaluate import development, METHODS
from retrieval import Retriever, tokenize


def compare(engine, text, examples):
    ranks, times, scores = engine.search(text)
    positions = {m: {doc: i for i, doc in enumerate(v, 1)} for m, v in ranks.items()}
    matches = {}
    for ids in ranks.values():
        for doc in ids[:10]:
            title, abstract = engine.docs[doc]
            matches[doc] = dict(title=title, abstract=abstract,
                                ranks={m: positions[m].get(doc) for m in METHODS},
                                scores={m: scores[m].get(doc) for m in METHODS})
    qid, labels = examples.get(text.strip(), (None, set()))
    return dict(docs=matches, query=text, qid=qid, relevant=sorted(labels),
                rankings={m: v[:10] for m,v in ranks.items()}, ms=times,
                truncated=len(engine.model.tokenizer(text)["input_ids"]) > 256,
                words=list(dict.fromkeys(tokenize(text))))


class Handler(BaseHTTPRequestHandler):
    def send(self, data, status=200):
        page = isinstance(data, bytes)
        if not page:
            data = json.dumps(data).encode()
        self.send_response(status)
        self.send_header("Content-Type", ("text/html" if page else "application/json")+"; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.path == "/":
            self.send(Path(__file__).with_name("inspector.html").read_bytes())
        elif self.path == "/examples":
            self.send({i: q for q, (i, _) in self.server.examples.items() if i in {"1387","1156","469"}})
        else:
            self.send({"error":"Unknown page."}, 404)

    def do_POST(self):
        if self.path != "/search" or self.headers.get_content_type() != "application/json":
            return self.send({"error":"Expected a JSON search request."}, 400)
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if not 0 < length <= 8192:
                raise ValueError("Request too large or empty.")
            body = json.loads(self.rfile.read(length))
            if not isinstance(body, dict) or not isinstance(body.get("query"), str):
                raise ValueError("Enter a scientific claim.")
            self.send(compare(self.server.engine, body["query"], self.server.examples))
        except ValueError as err:
            self.send({"error": str(err)}, 400)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=8766)
    args = parser.parse_args()
    engine = Retriever()
    examples = {q:(i,rel) for i,q,rel in development()[0]}
    with HTTPServer(("127.0.0.1", args.port), Handler) as server:
        server.engine = engine
        server.examples = examples
        print(f"Ready at http://127.0.0.1:{args.port}/", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
