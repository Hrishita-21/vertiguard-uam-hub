"""Policy-grounded recovery demo using LangChain documents and FAISS."""

from dataclasses import asdict

import numpy as np

from core.models import RecoveryCase

try:
    import faiss
    from langchain_core.documents import Document
    HAS_RETRIEVAL = True
except ImportError:  # The UI still works before optional packages are installed.
    faiss = None
    Document = None
    HAS_RETRIEVAL = False


class RecoveryAssistant:
    def __init__(self, documents: list[dict[str, str]]):
        self.documents = documents
        self.langchain_docs = [Document(page_content=d["text"], metadata={"id": d["id"], "title": d["title"]}) for d in documents] if HAS_RETRIEVAL else []
        self.vocabulary = sorted({word.lower().strip(".,") for d in documents for word in d["text"].split()})
        self.index = self._build_index() if HAS_RETRIEVAL else None

    def _vector(self, text: str) -> np.ndarray:
        words = text.lower().split()
        vector = np.array([words.count(word) for word in self.vocabulary], dtype="float32")
        norm = np.linalg.norm(vector)
        return vector / norm if norm else vector

    def _build_index(self):
        vectors = np.vstack([self._vector(d.page_content) for d in self.langchain_docs]).astype("float32")
        index = faiss.IndexFlatIP(vectors.shape[1])
        index.add(vectors)
        return index

    def retrieve(self, query: str, k: int = 2) -> list[dict[str, str]]:
        if self.index is not None:
            _, ids = self.index.search(np.array([self._vector(query)]).astype("float32"), k)
            return [self.documents[i] for i in ids[0] if i >= 0]
        scored = []
        query_words = set(query.lower().split())
        for document in self.documents:
            score = len(query_words & set(document["text"].lower().split()))
            scored.append((score, document))
        return [document for _, document in sorted(scored, key=lambda item: item[0], reverse=True)[:k]]

    def recommend(self, case: RecoveryCase) -> dict:
        query = f"{case.disruption} {case.delay_min} minutes ground transport passenger care"
        sources = self.retrieve(query)
        eligible = case.sla_eligible and case.delay_min >= 30
        return {
            "case": asdict(case),
            "eligible": eligible,
            "compensation": "₹500 fare credit" if eligible else "No SLA credit triggered",
            "voucher": "₹350 targeted ground-taxi voucher" if eligible else "No voucher prepared",
            "action": "Prepare for operator approval" if eligible else "Monitor and close after arrival",
            "sources": sources,
            "index_status": "FAISS index active" if self.index is not None else "Lexical fallback active",
        }
