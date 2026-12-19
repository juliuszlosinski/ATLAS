"""Indeksowanie dokumentów: PDF na fragmenty, wektory i indeks BM25."""

import pickle
import re
import unicodedata
from collections import Counter
from collections.abc import Iterator
from dataclasses import asdict, dataclass
from pathlib import Path

import ollama
import pymupdf
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, PointStruct, VectorParams
from rank_bm25 import BM25Okapi

from config import (
    BM25_PATH,
    CHUNK_CHARS,
    CHUNK_OVERLAP,
    COLLECTION,
    EMBED_DIMENSION,
    EMBED_MODEL,
    PDF_DIRECTORY,
    QDRANT_DIRECTORY,
)


@dataclass
class Chunk:
    """Fragment dokumentu razem z miejscem, z którego pochodzi."""

    id: int
    source: str
    page: int
    text: str


def clean(text: str) -> str:
    """Normalizuje znaki, skleja słowa i zamienia białe znaki na spacje."""
    text = unicodedata.normalize("NFKC", text)
    text = re.sub(r"-\n(\w)", r"\1", text)
    return re.sub(r"\s+", " ", text).strip()


def read_pdf(path: Path) -> Iterator[tuple[int, str]]:
    """Zwraca kolejne pary (numer strony, tekst) z jednego pliku PDF."""
    with pymupdf.open(path) as document:
        for number, page in enumerate(document, start=1):
            text = clean(page.get_text())
            if text:
                yield number, text


def split(
    text: str, size: int = CHUNK_CHARS, overlap: int = CHUNK_OVERLAP
) -> list[str]:
    """Tnie tekst na fragmenty o długości do `size` znaków z zakładką."""
    pieces = []
    start = 0
    while start < len(text):
        end = min(start + size, len(text))
        if end < len(text):
            space = text.rfind(" ", start, end)
            if space > start + size // 2:
                end = space
        pieces.append(text[start:end].strip())
        if end == len(text):
            break
        start = end - overlap
    return pieces


def load_chunks(directory: Path = PDF_DIRECTORY) -> list[Chunk]:
    """Wczytuje wszystkie pliki PDF z folderu i tnie je na fragmenty."""
    chunks = []
    for path in sorted(directory.glob("*.pdf")):
        for page, text in read_pdf(path):
            for piece in split(text):
                chunks.append(Chunk(len(chunks), path.stem, page, piece))
    return chunks


def embed(texts: list[str]) -> list[list[float]]:
    """Zamienia teksty na wektory modelem embeddingów z Ollamy."""
    response = ollama.embed(model=EMBED_MODEL, input=texts)
    return [list(vector) for vector in response.embeddings]


def tokenize(text: str) -> list[str]:
    """Dzieli tekst na słowa pisane małymi literami (dla BM25)."""
    return re.findall(r"\w+", text.lower())


def build_vector_index(chunks: list[Chunk], batch_size: int = 32) -> None:
    """Zapisuje wektory wszystkich fragmentów w lokalnej bazie Qdrant."""
    client = QdrantClient(path=str(QDRANT_DIRECTORY))
    if client.collection_exists(COLLECTION):
        client.delete_collection(COLLECTION)
    client.create_collection(
        COLLECTION,
        vectors_config=VectorParams(
            size=EMBED_DIMENSION, distance=Distance.COSINE
        ),
    )
    for start in range(0, len(chunks), batch_size):
        batch = chunks[start : start + batch_size]
        vectors = embed([chunk.text for chunk in batch])
        points = [
            PointStruct(id=chunk.id, vector=vector, payload=asdict(chunk))
            for chunk, vector in zip(batch, vectors, strict=True)
        ]
        client.upsert(COLLECTION, points)
        print(f" wektory: {start + len(batch)}/{len(chunks)}")
    client.close()


def build_bm25_index(chunks: list[Chunk]) -> None:
    """Buduje indeks słów kluczowych BM25 i zapisuje go na dysku."""
    bm25 = BM25Okapi([tokenize(chunk.text) for chunk in chunks])
    data = {"bm25": bm25, "chunks": [asdict(chunk) for chunk in chunks]}
    with BM25_PATH.open("wb") as file:
        pickle.dump(data, file)


if __name__ == "__main__":
    chunks = load_chunks()
    print(f"Fragmentów: {len(chunks)}")
    for source, count in Counter(chunk.source for chunk in chunks).items():
        print(f" {source}: {count}")
    build_vector_index(chunks)
    build_bm25_index(chunks)
    print("Indeksy gotowe.")
