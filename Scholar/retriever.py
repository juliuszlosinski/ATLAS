"""Wyszukiwanie hybrydowe: BM25 i wektory połączone metodą RRF."""

import pickle

from qdrant_client import QdrantClient

from config import BM25_PATH, CANDIDATES, COLLECTION, QDRANT_DIRECTORY, TOP_K
from ingest import Chunk, embed, tokenize

RRF_K = 60


def reciprocal_rank_fusion(
    rankings: list[list[int]], k: int = RRF_K
) -> list[int]:
    """Łączy kilka rankingów w jeden: wysoko jest to, co wysoko wszędzie."""
    scores: dict[int, float] = {}
    for ranking in rankings:
        for position, chunk_id in enumerate(ranking, start=1):
            scores[chunk_id] = scores.get(chunk_id, 0.0) + 1 / (k + position)
    return sorted(scores, key=scores.__getitem__, reverse=True)


class Retriever:
    """Wyszukiwarka fragmentów: słowa kluczowe i znaczenie naraz."""

    def __init__(self) -> None:
        """Wczytuje indeks BM25 z dysku i otwiera bazę Qdrant."""
        with BM25_PATH.open("rb") as file:
            data = pickle.load(file)
        self.bm25 = data["bm25"]
        self.chunks = [Chunk(**chunk) for chunk in data["chunks"]]
        self.client = QdrantClient(path=str(QDRANT_DIRECTORY))

    def keyword_search(self, query: str, limit: int = CANDIDATES) -> list[int]:
        """Zwraca numery fragmentów z tymi samymi słowami co pytanie."""
        scores = self.bm25.get_scores(tokenize(query))
        ranked = sorted(
            range(len(scores)), key=scores.__getitem__, reverse=True
        )
        return [index for index in ranked[:limit] if scores[index] > 0]

    def vector_search(self, query: str, limit: int = CANDIDATES) -> list[int]:
        """Zwraca numery fragmentów najbliższych pytaniu znaczeniem."""
        vector = embed([query])[0]
        result = self.client.query_points(
            COLLECTION, query=vector, limit=limit
        )
        return [int(point.id) for point in result.points]

    def search(self, query: str, top_k: int = TOP_K) -> list[Chunk]:
        """Zwraca najlepsze fragmenty według obu wyszukiwarek naraz."""
        fused = reciprocal_rank_fusion(
            [self.keyword_search(query), self.vector_search(query)]
        )
        return [self.chunks[index] for index in fused[:top_k]]

    def close(self) -> None:
        """Zamyka bazę Qdrant, żeby zwolnić plik dla innych programów."""
        self.client.close()


if __name__ == "__main__":
    retriever = Retriever()
    for query in ["What are reflection tokens?", "Jak działa CRAG?"]:
        print(f"\n=== {query}")
        for chunk in retriever.search(query):
            print(f"[{chunk.source}, s. {chunk.page}] {chunk.text[:90]}...")
    retriever.close()
