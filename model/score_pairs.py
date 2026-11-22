"""ExamGuard Lite - similarity scoring. Uses only numpy, onnxruntime, tokenizers.

The ONNX model already does mean pooling and L2 normalisation internally
(same as the training/export wrapper), so embed() returns unit-length vectors.
"""
import os
import json
import numpy as np
import onnxruntime as ort
from tokenizers import Tokenizer

_DIR = os.path.dirname(os.path.abspath(__file__))
_MODEL_FILE = os.environ.get("EXAMGUARD_MODEL", "model_int8.onnx")

with open(os.path.join(_DIR, "config.json")) as _f:
    CONFIG = json.load(_f)

_tk = Tokenizer.from_file(os.path.join(_DIR, "tokenizer.json"))
_tk.enable_truncation(max_length=CONFIG["max_seq_len"])
_tk.enable_padding()

_opts = ort.SessionOptions()
_opts.intra_op_num_threads = 1   # Render free tier has only 0.1 CPU
_sess = ort.InferenceSession(os.path.join(_DIR, _MODEL_FILE), _opts,
                             providers=["CPUExecutionProvider"])


def embed(texts, batch_size=16):
    """list[str] -> float32 array (n, 384), each row has length 1."""
    out = []
    for i in range(0, len(texts), batch_size):
        enc = _tk.encode_batch(list(texts[i:i + batch_size]))
        ids = np.array([e.ids for e in enc], dtype=np.int64)
        mask = np.array([e.attention_mask for e in enc], dtype=np.int64)
        out.append(_sess.run(["embedding"],
                             {"input_ids": ids, "attention_mask": mask})[0])
    if not out:
        return np.zeros((0, 384), dtype=np.float32)
    return np.vstack(out)


def score_pairs(E, pairs):
    """E: embeddings from embed(); pairs: list of (i, j) -> cosine scores."""
    if len(pairs) == 0:
        return np.zeros(0, dtype=np.float32)
    p = np.asarray(pairs, dtype=np.int64)
    return np.sum(E[p[:, 0]] * E[p[:, 1]], axis=1)
