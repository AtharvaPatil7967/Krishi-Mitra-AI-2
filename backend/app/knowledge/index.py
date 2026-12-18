"""Exact inner product for normalized CPU vectors, keyed to ordered passage IDs."""
from hashlib import sha256
import faiss
import numpy as np
from app.knowledge.embedding import MODEL, encode

def build(rows):
    index = faiss.IndexFlatIP(256)
    if rows:
        vectors = encode([r["title"] + ". " + r["body"] for r in rows])
        index.add(vectors)
    return faiss.serialize_index(index).tobytes()

def fingerprint(blob, ids):
    return sha256(MODEL.encode() + b"\0" + blob + "\n".join(map(str,ids)).encode()).hexdigest()

def restore(blob, ids, model, checksum):
    if model != MODEL or len(blob) != 45 + 1024 * len(ids) or fingerprint(blob, ids) != checksum:
        raise ValueError("Index checksum, mapping or embedding revision mismatch")
    index = faiss.deserialize_index(np.frombuffer(blob, dtype="uint8"))
    if index.d != 256 or index.ntotal != len(ids) or index.metric_type != faiss.METRIC_INNER_PRODUCT:
        raise ValueError("Invalid FAISS artifact")
    return index
