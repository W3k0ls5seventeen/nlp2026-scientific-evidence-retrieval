"""Download pinned SciFact and MiniLM resources and verify their SHA-256 hashes."""
import argparse
import hashlib
import json
from pathlib import Path
from urllib.request import urlopen
from shutil import copyfileobj

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
DATA = ROOT / "data"
CORPUS = DATA / "scifact.zip"
NAME = "sentence-transformers/all-MiniLM-L6-v2"
MODEL = ROOT / "models" / NAME.split("/")[-1]
REVISION = "1110a243fdf4706b3f48f1d95db1a4f5529b4d41"
BEIR = "https://public.ukp.informatik.tu-darmstadt.de/thakur/BEIR/datasets/scifact.zip"
HASHES = json.loads((HERE / "sha256.json").read_text())


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def check(download=False, mirror=False):
    base = (f"https://www.modelscope.cn/models/{NAME}/resolve/master" if mirror
            else f"https://huggingface.co/{NAME}/resolve/{REVISION}")
    for name, expected in HASHES.items():
        path = ROOT / name
        if path.is_file() and digest(path) == expected:
            continue
        if path.exists() or not download:
            raise ValueError(f"Missing or invalid {path}. Check the file and run assets.py.")
        path.parent.mkdir(exist_ok=True, parents=True)
        url = BEIR if path == CORPUS else base + "/" + path.relative_to(MODEL).as_posix()
        print("Downloading", url, flush=True)
        part = path.with_suffix(path.suffix + ".part")
        with urlopen(url, timeout=120) as response, part.open("wb") as out:
            copyfileobj(response, out)
        if digest(part) != expected:
            raise ValueError(f"SHA-256 mismatch for {part}")
        part.replace(path)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--mirror", action="store_true", help="Use ModelScope for the model files")
    check(True, parser.parse_args().mirror)
    print("All files match the pinned checksums.")
