"""Prompty i schematy odpowiedzi dla kolejnych kroków agenta."""

from pydantic import BaseModel, Field

from ingest import Chunk

NO_ANSWER = "Nie znalazłem odpowiedzi w dokumentach."

ANSWER_PROMPT = """You are ATLAS Scholar, an assistant that answers \
questions about scientific papers.
Use ONLY the information in the sources below. The sources are in \
English, the question may be in another language: understand it, then \
write the answer in the language of the question.
After every claim put the number of its source in brackets, e.g. [1].
Only if the sources say nothing about the question, reply exactly: \
{no_answer}

Sources:
{context}

Question: {question}"""

GRADE_PROMPT = """You check search results for a question-answering system.
Mark the passage as relevant if it is about the same topic as the \
question and contains information that could help to answer it, even \
partially. Mark it as not relevant if it is about something else.
The question may be in another language than the passage.

Question: {question}

Passage:
{text}"""

REWRITE_PROMPT = """The search for the question below found nothing \
useful. Write a better search query: short, in English, with the key \
technical terms from the question.

Question: {question}
Previous query: {query}"""


CHECK_PROMPT = """You verify answers of a question-answering system.
The sources are numbered. The answer may paraphrase or translate them.
Mark the answer as grounded if its claims can be found in the sources, \
even in other words. Mark it as not grounded if it states facts that \
are missing from the sources or contradict them.

Sources:
{context}

Answer:
{answer}"""


class Grade(BaseModel):
    """Ocena jednego fragmentu."""

    relevant: bool = Field(description="Czy fragment pomaga odpowiedzieć")


class Rewrite(BaseModel):
    """Nowe zapytanie do wyszukiwarki."""

    query: str = Field(description="Krótkie zapytanie po angielsku")


class Check(BaseModel):
    """Wynik kontroli odpowiedzi."""

    reason: str = Field(description="Krótkie uzasadnienie")
    grounded: bool = Field(description="Czy odpowiedź wynika ze źródeł")


def format_context(chunks: list[Chunk]) -> str:
    """Numeruje fragmenty tak, żeby model mógł je cytować."""
    return "\n\n".join(
        f"[{number}] {chunk.source}, s. {chunk.page}\n{chunk.text}"
        for number, chunk in enumerate(chunks, start=1)
    )
