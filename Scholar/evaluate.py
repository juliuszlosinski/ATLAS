"""Ewaluacja: zwykły RAG kontra agent na tym samym zestawie pytań."""

import csv
import json
import time
from pathlib import Path

from baseline import answer as baseline_answer
from config import JUDGE_MODEL, ROOT
from graph import build_agent, run
from ingest import Chunk
from llm import ask_structured
from prompts import CHECK_PROMPT, NO_ANSWER, Check, format_context
from retriever import Retriever

QUESTIONS_PATH = ROOT / "evaluation" / "questions.json"
RESULTS_PATH = ROOT / "evaluation" / "results.csv"


def is_correct(expected: str | None, text: str, chunks: list[Chunk]) -> bool:
    """Trafiony dokument źródłowy albo odmowa, gdy odpowiedzi nie ma."""
    if expected is None:
        return NO_ANSWER in text
    return any(chunk.source == expected for chunk in chunks)


def is_grounded(text: str, chunks: list[Chunk]) -> bool:
    """Ta sama kontrola co w agencie, użyta jako sędzia dla obu wariantów."""
    if not chunks or NO_ANSWER in text:
        return True
    verdict = ask_structured(
        JUDGE_MODEL,
        CHECK_PROMPT.format(context=format_context(chunks), answer=text),
        Check,
    )
    return verdict.grounded


def evaluate(path: Path = QUESTIONS_PATH) -> list[dict]:
    """Zadaje każde pytanie obu wariantom i zbiera wyniki."""
    questions = json.loads(path.read_text(encoding="utf-8"))
    retriever = Retriever()
    agent = build_agent(retriever)
    rows = []
    for item in questions:
        question, expected = item["question"], item["source"]

        started = time.perf_counter()
        text, chunks = baseline_answer(question, retriever)
        rows.append(
            {
                "variant": "baseline",
                "question": question,
                "correct": is_correct(expected, text, chunks),
                "grounded": is_grounded(text, chunks),
                "seconds": round(time.perf_counter() - started, 1),
            }
        )

        started = time.perf_counter()
        state = run(question, agent)
        rows.append(
            {
                "variant": "agent",
                "question": question,
                "correct": is_correct(
                    expected, state["answer"], state["documents"]
                ),
                "grounded": state["grounded"],
                "seconds": round(time.perf_counter() - started, 1),
            }
        )
        print(f"  {question[:60]}")
    retriever.close()
    return rows


def summarize(rows: list[dict]) -> None:
    """Wypisuje tabelę: trafność, zgodność ze źródłami i czas."""
    print(f"\n{'wariant':<10}{'trafność':>10}{'zgodność':>10}{'czas [s]':>10}")
    for variant in ("baseline", "agent"):
        subset = [row for row in rows if row["variant"] == variant]
        correct = sum(row["correct"] for row in subset) / len(subset)
        grounded = sum(row["grounded"] for row in subset) / len(subset)
        seconds = sum(row["seconds"] for row in subset) / len(subset)
        print(
            f"{variant:<10}{correct:>10.0%}{grounded:>10.0%}{seconds:>10.1f}"
        )


if __name__ == "__main__":
    results = evaluate()
    with RESULTS_PATH.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=results[0].keys())
        writer.writeheader()
        writer.writerows(results)
    summarize(results)
