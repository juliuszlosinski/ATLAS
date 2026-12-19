"""Rozmowa z modelami w Ollamie: zwykły tekst albo obiekt Pydantic."""

from typing import TypeVar

import ollama
from pydantic import BaseModel

from config import JUDGE_MODEL

Schema = TypeVar("Schema", bound=BaseModel)


def ask(model: str, prompt: str) -> str:
    """Wysyła prompt do modelu i zwraca odpowiedź jako tekst."""
    response = ollama.chat(
        model=model,
        messages=[{"role": "user", "content": prompt}],
        options={"temperature": 0},
    )
    return response.message.content


def ask_structured(model: str, prompt: str, schema: type[Schema]) -> Schema:
    """Wysyła prompt i wymusza odpowiedź zgodną ze schematem JSON."""
    response = ollama.chat(
        model=model,
        messages=[{"role": "user", "content": prompt}],
        format=schema.model_json_schema(),
        options={"temperature": 0},
    )
    return schema.model_validate_json(response.message.content)


if __name__ == "__main__":

    class Sentiment(BaseModel):
        """Przykładowy schemat: czy zdanie jest pozytywne."""

        positive: bool

    print(ask(JUDGE_MODEL, "Say hello in Polish, in one short sentence."))
    question = "Is this sentence positive? 'I love this paper.'"
    verdict = ask_structured(JUDGE_MODEL, question, Sentiment)
    print(verdict, type(verdict).__name__, verdict.positive)
