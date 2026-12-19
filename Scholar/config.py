"""Ustawienia ATLAS Scholar: ścieżki, modele i parametry wyszukiwania."""

from pathlib import Path

ROOT = Path(__file__).parent
PDF_DIRECTORY = ROOT / "data" / "pdf"
QDRANT_DIRECTORY = ROOT / "data" / "qdrant"
BM25_PATH = ROOT / "data" / "bm25.pkl"
COLLECTION = "scholar"

EMBED_MODEL = "bge-m3"
EMBED_DIMENSION = 1024
ANSWER_MODEL = "qwen2.5:7b"
JUDGE_MODEL = "qwen2.5:3b"

CHUNK_CHARS = 800
CHUNK_OVERLAP = 150
CANDIDATES = 20
TOP_K = 6

MAX_RETRIEVALS = 2
MAX_GENERATIONS = 2
