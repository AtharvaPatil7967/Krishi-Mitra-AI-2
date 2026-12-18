"""English Model2Vec static token embeddings, using only pinned, non-executable assets."""
from functools import lru_cache
from hashlib import sha1, sha256
import numpy as np
from safetensors.numpy import load as load_tensors
from tokenizers import Tokenizer
from app.knowledge.catalog import ROOT

REV = "bf8b056651a2c21b8d2565580b8569da283cab23"
MODEL = "minishlab/potion-base-8M@" + REV + ":mean-l2-v1"
DIR = ROOT / "models" / "knowledge" / REV
FILES = {
    "model.safetensors": (30236760, "f65d0f325faadc1e121c319e2faa41170d3fa07d8c89abd48ca5358d9a223de2"),
    "tokenizer.json": (683666, "3e511f68ccf95c33b9ffd214a94c6d25bdb3034f"),
}

def check(name, raw):
    size, expected = FILES[name]
    digest = sha256(raw).hexdigest() if name.endswith("safetensors") else sha1(
        b"blob " + str(len(raw)).encode() + b"\0" + raw
    ).hexdigest()
    if len(raw) != size or digest != expected:
        raise ValueError("Embedding asset checksum mismatch")

@lru_cache(maxsize=1)
def assets():
    blobs = {}
    for name in FILES:
        blobs[name] = (DIR / name).read_bytes()
        check(name, blobs[name])
    weights = load_tensors(blobs["model.safetensors"])["embeddings"]
    tokenizer = Tokenizer.from_str(blobs["tokenizer.json"].decode())
    return tokenizer, weights

def encode(texts):
    tok, weights = assets()
    vectors = np.zeros((len(texts), weights.shape[1]), dtype="float32")
    unknown = tok.token_to_id("[UNK]")
    for i, tokens in enumerate(tok.encode_batch(texts, add_special_tokens=False)):
        ids = [t for t in tokens.ids if t != unknown]
        if ids:
            vector = weights[ids].mean(axis=0)
            vectors[i] = vector / max(np.linalg.norm(vector), 1e-12)
    return vectors
