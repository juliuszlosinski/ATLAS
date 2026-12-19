"""Zwykły RAG: jedno wyszukiwanie i jedna odpowiedź, bez agenta."""

import sys

from config import ANSWER_MODEL
from ingest import Chunk
from llm import ask
from prompts import ANSWER_PROMPT, NO_ANSWER, format_context
from retriever import Retriever


def answer(question: str, retriever: Retriever) -> tuple[str, list[Chunk]]:
    """Wyszukuje fragmenty i prosi model o odpowiedź z cytatami."""
    chunks = retriever.search(question)
    prompt = ANSWER_PROMPT.format(
        no_answer=NO_ANSWER,
        context=format_context(chunks),
        question=question,
    )
    return ask(ANSWER_MODEL, prompt), chunks


if __name__ == "__main__":
    question = " ".join(sys.argv[1:]) or "What are reflection tokens?"
    retriever = Retriever()
    text, chunks = answer(question, retriever)
    retriever.close()
    print(text, "\n")
    for number, chunk in enumerate(chunks, start=1):
        print(f"[{number}] {chunk.source}, s. {chunk.page}")
