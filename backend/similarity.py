import json
import os
import re
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

MODEL_DIR = Path(__file__).resolve().parent.parent / "model"
CONFIG_PATH = MODEL_DIR / "config.json"
ONNX_PATH = MODEL_DIR / os.getenv("EXAMGUARD_MODEL", "model_int8.onnx")


def clean_text(text: str) -> str:
    return re.sub(r"\s+", " ", (text or "").strip())


def split_sentences(text: str) -> List[str]:
    parts = [s.strip() for s in re.split(r"(?<=[.!?])\s+|\n+", clean_text(text)) if s.strip()]
    return parts if parts else ([clean_text(text)] if clean_text(text) else [])


class SimilarityEngine:
    def __init__(self) -> None:
        self.requested_backend = os.getenv("SIMILARITY_BACKEND", "trained").strip().lower()
        self.active_backend = "tfidf"
        self.model_loaded = False
        self.model_version = "tfidf-v1"
        self.min_words = 8
        self.threshold_medium = 0.70
        self.threshold_high = 0.85
        self._scorer = None
        self._fastembed_model = None
        self._load_config_and_model()

    def _load_config_and_model(self) -> None:
        if CONFIG_PATH.exists():
            try:
                cfg = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
                self.min_words = int(cfg.get("min_words", self.min_words))
                self.threshold_medium = float(cfg.get("threshold_medium", self.threshold_medium))
                self.threshold_high = float(cfg.get("threshold_high", self.threshold_high))
                self.model_version = str(cfg.get("model_version", self.model_version))
            except Exception as exc:
                print("Warning: failed to load model/config.json:", repr(exc))

        if self.requested_backend == "trained" and ONNX_PATH.exists():
            try:
                if str(MODEL_DIR) not in sys.path:
                    sys.path.insert(0, str(MODEL_DIR))
                import score_pairs  # model/score_pairs.py: tokenizer + ONNX session, same preprocessing as training

                self._scorer = score_pairs
                self.active_backend = "trained"
                self.model_loaded = True
                self.model_version = f"onnx:{self.model_version}"
                return
            except Exception as exc:
                print("Warning: ONNX model load failed, checking fallback:", repr(exc))

        if self.requested_backend in ("trained", "pretrained"):
            try:
                from fastembed import TextEmbedding

                self._fastembed_model = TextEmbedding(model_name="BAAI/bge-small-en-v1.5")
                self.active_backend = "pretrained"
                self.model_loaded = True
                self.model_version = "fastembed-bge-small-en-v1.5"
                return
            except Exception:
                pass

        self.active_backend = "tfidf"
        self.model_loaded = False
        self.model_version = "tfidf-fallback"

    def _embed_texts(self, texts: List[str]) -> Tuple[Any, Optional[TfidfVectorizer]]:
        if self.active_backend == "trained" and self._scorer is not None:
            return np.asarray(self._scorer.embed(texts), dtype=np.float32), None
        if self.active_backend == "pretrained" and self._fastembed_model is not None:
            embs = np.array(list(self._fastembed_model.embed(texts)), dtype=np.float32)
            norms = np.linalg.norm(embs, axis=1, keepdims=True)
            norms[norms == 0] = 1.0
            return embs / norms, None

        vec = TfidfVectorizer(stop_words="english")
        mat = vec.fit_transform(texts)
        return mat, vec

    def _pair_cosine(self, mat_or_embs: Any, i: int, j: int) -> float:
        if isinstance(mat_or_embs, np.ndarray):
            val = float(np.dot(mat_or_embs[i], mat_or_embs[j]))
        else:
            val = float(cosine_similarity(mat_or_embs[i], mat_or_embs[j])[0][0])
        return round(max(0.0, min(1.0, val)), 3)

    def _sentence_matches(
        self, a_text: str, b_text: str, vec: Optional[TfidfVectorizer], fallback_score: float
    ) -> List[Dict[str, Any]]:
        a_sents = split_sentences(a_text)
        b_sents = split_sentences(b_text)
        if not a_sents or not b_sents:
            return []

        matches: List[Dict[str, Any]] = []
        if self.active_backend == "trained" and self._scorer is not None:
            a_emb = np.asarray(self._scorer.embed(a_sents), dtype=np.float32)
            b_emb = np.asarray(self._scorer.embed(b_sents), dtype=np.float32)
            sim_mat = a_emb @ b_emb.T
            for idx_a, sa in enumerate(a_sents):
                best_j = int(np.argmax(sim_mat[idx_a]))
                best_s = round(float(sim_mat[idx_a][best_j]), 3)
                if best_s >= 0.55:
                    matches.append({"a_sentence": sa, "b_sentence": b_sents[best_j], "score": best_s})
        elif self.active_backend == "pretrained" and self._fastembed_model is not None:
            a_emb = np.array(list(self._fastembed_model.embed(a_sents)), dtype=np.float32)
            b_emb = np.array(list(self._fastembed_model.embed(b_sents)), dtype=np.float32)
            a_emb /= np.clip(np.linalg.norm(a_emb, axis=1, keepdims=True), 1e-8, None)
            b_emb /= np.clip(np.linalg.norm(b_emb, axis=1, keepdims=True), 1e-8, None)
            sim_mat = a_emb @ b_emb.T
            for idx_a, sa in enumerate(a_sents):
                best_j = int(np.argmax(sim_mat[idx_a]))
                best_s = round(float(sim_mat[idx_a][best_j]), 3)
                if best_s >= 0.55:
                    matches.append({"a_sentence": sa, "b_sentence": b_sents[best_j], "score": best_s})
        elif vec is not None:
            try:
                a_mat = vec.transform(a_sents)
                b_mat = vec.transform(b_sents)
                sim_mat = cosine_similarity(a_mat, b_mat)
                for idx_a, sa in enumerate(a_sents):
                    best_j = int(np.argmax(sim_mat[idx_a]))
                    best_s = round(float(sim_mat[idx_a][best_j]), 3)
                    if best_s >= 0.35:
                        matches.append({"a_sentence": sa, "b_sentence": b_sents[best_j], "score": best_s})
            except Exception:
                matches = []

        if not matches and fallback_score >= 0.50:
            matches.append({"a_sentence": a_sents[0], "b_sentence": b_sents[0], "score": fallback_score})

        matches.sort(key=lambda m: m["score"], reverse=True)
        return matches[:5]

    def risk_for(self, score: float) -> str:
        if score >= self.threshold_high:
            return "high"
        if score >= self.threshold_medium:
            return "medium"
        return "low"

    def score_submissions(self, submissions: List[Tuple[str, str]]) -> Tuple[List[Dict[str, Any]], List[str]]:
        usable: List[Tuple[str, str]] = []
        skipped: List[str] = []

        for student_id, raw_answer in submissions:
            cleaned = clean_text(raw_answer)
            if len(cleaned.split()) >= self.min_words:
                usable.append((student_id, cleaned))
            else:
                skipped.append(student_id)

        if len(usable) < 2:
            return [], skipped

        texts = [ans for _, ans in usable]
        mat_or_embs, vec = self._embed_texts(texts)

        n = len(usable)
        candidates = [
            (self._pair_cosine(mat_or_embs, i, j), i, j)
            for i in range(n) for j in range(i + 1, n)
        ]
        candidates.sort(key=lambda c: c[0], reverse=True)

        scored_pairs: List[Dict[str, Any]] = []
        for sim, i, j in candidates[:20]:  # sentence matching only for the top 20 pairs
            matches = self._sentence_matches(usable[i][1], usable[j][1], vec, sim)
            scored_pairs.append({
                "student_a": usable[i][0],
                "student_b": usable[j][0],
                "similarity": sim,
                "risk": self.risk_for(sim),
                "matches": matches,
            })
        return scored_pairs, skipped


engine_singleton = SimilarityEngine()