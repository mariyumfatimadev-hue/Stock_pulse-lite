from pathlib import Path
from typing import Any

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

BASE_DIR = Path(__file__).resolve().parents[1]
KB_DIR = BASE_DIR / "knowledge_base"


def _trim_at_boundary(text: str, limit: int = 900) -> str:
    if len(text) <= limit:
        return text
    cut = text.rfind(" ", 0, limit)
    return text[: cut if cut != -1 else limit].rstrip() + "..."


class TfidfRagStore:
    def __init__(self) -> None:
        self.chunks: list[dict[str, str]] = []
        self.vectorizer: TfidfVectorizer | None = None
        self.matrix = None
        self._build_index()

    def _chunk_text(self, text: str, chunk_size: int = 500, overlap: int = 80) -> list[str]:
        text = " ".join(text.split()) 
        chunks: list[str] = []
        start = 0
        while start < len(text):
            end = min(start + chunk_size, len(text))
            if end < len(text):
                cut = text.rfind(" ", start, end + 1)
                if cut > start:
                    end = cut
            piece = text[start:end].strip()
            if piece:
                chunks.append(piece)
            if end >= len(text):
                break
            next_start = max(end - overlap, start + 1)
            space = text.find(" ", next_start - 1, end)
            start = space + 1 if space != -1 else next_start
        return chunks

    def _build_index(self) -> None:
        docs: list[dict[str, str]] = []
        if KB_DIR.exists():
            for md_path in sorted(KB_DIR.glob("*.md")):
                text = md_path.read_text(encoding="utf-8")
                for part in self._chunk_text(text):
                    docs.append({"source": md_path.name, "text": part})

        self.chunks = docs
        if not docs:
            return

        self.vectorizer = TfidfVectorizer(
            stop_words="english",
            token_pattern=r"(?u)\b\w+\b",
        )
        self.matrix = self.vectorizer.fit_transform([d["text"] for d in docs])

    def ask(self, question: str, top_k: int = 3) -> dict[str, Any]:
        if not self.chunks or self.vectorizer is None or self.matrix is None:
            return {
                "answer": (
                    "No markdown documents were found in the knowledge base. "
                    "Check /api/summary for exact gross revenue and audit metrics."
                ),
                "sources": [],
                "metric_basis": "gross_revenue_no_cogs",
            }

        q_vec = self.vectorizer.transform([question])
        scores = cosine_similarity(q_vec, self.matrix)[0]
        top_indices = np.argsort(scores)[::-1][:top_k]

        selected: list[dict[str, str]] = []
        sources: list[str] = []
        for idx in top_indices:
            if scores[idx] > 0:
                item = self.chunks[idx]
                selected.append(item)
                if item["source"] not in sources:
                    sources.append(item["source"])

        if not selected:
            answer = (
                "Exact numbers, product rankings, or forecasts are not in the "
                "knowledge base for this question. Use /api/summary for KPIs, "
                "/api/products/watchlist for products, and /api/predict for the "
                "baseline gross-revenue forecast."
            )
        else:
            joined = " ".join(s["text"] for s in selected)
            answer = (
                f"Based on the knowledge base: {_trim_at_boundary(joined, 900)}\n\n"
                "(Note: Exact totals and predictions are not guessed here; "
                "the dataset has no COGS or profit columns, only gross revenue "
                "and audit metrics.)"
            )

        return {
            "answer": answer,
            "sources": sources,
            "metric_basis": "gross_revenue_no_cogs",
        }


_rag_store: TfidfRagStore | None = None


def ask_rag(question: str) -> dict[str, Any]:
    global _rag_store
    if _rag_store is None:
        _rag_store = TfidfRagStore()
    return _rag_store.ask(question)