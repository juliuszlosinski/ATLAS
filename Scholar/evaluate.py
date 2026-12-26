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
FIELDS = ["variant", "question", "correct", "grounded", "seconds", "answer"]


def is_correct(expected: str | None, text: str, chunks: list[Chunk]) -> bool:
    """Odpowiedź z właściwej publikacji albo odmowa, gdy odpowiedzi nie ma."""
    refused = NO_ANSWER in text
    if expected is None:
        return refused
    return not refused and any(chunk.source == expected for chunk in chunks)


def is_grounded(text: str, chunks: list[Chunk]) -> bool:
    """Ta sama kontrola co w agencie, użyta jako sędzia dla zwykłego RAG."""
    if not chunks or NO_ANSWER in text:
        return True
    verdict = ask_structured(
        JUDGE_MODEL,
        CHECK_PROMPT.format(context=format_context(chunks), answer=text),
        Check,
    )
    return verdict.grounded


def load_results(path: Path = RESULTS_PATH) -> list[dict]:
    """Wczytuje zapisane wyniki, żeby nie powtarzać gotowych pytań."""
    if not path.exists():
        return []
    with path.open(newline="", encoding="utf-8") as file:
        return [
            {
                **row,
                "correct": row["correct"] == "True",
                "grounded": row["grounded"] == "True",
                "seconds": float(row["seconds"]),
            }
            for row in csv.DictReader(file)
        ]


def save_result(row: dict, path: Path = RESULTS_PATH) -> None:
    """Dopisuje jeden wynik od razu, żeby przerwanie nic nie zgubiło."""
    is_new = not path.exists()
    with path.open("a", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=FIELDS)
        if is_new:
            writer.writeheader()
        writer.writerow(row)


def evaluate(path: Path = QUESTIONS_PATH) -> None:
    """Zadaje brakujące pytania obu wariantom i zapisuje wyniki."""
    questions = json.loads(path.read_text(encoding="utf-8"))
    done = {(row["variant"], row["question"]) for row in load_results()}
    retriever = Retriever()
    agent = build_agent(retriever)
    for item in questions:
        question, expected = item["question"], item["source"]
        for variant in ("baseline", "agent"):
            if (variant, question) in done:
                continue
            started = time.perf_counter()
            if variant == "baseline":
                text, chunks = baseline_answer(question, retriever)
                seconds = time.perf_counter() - started
                grounded = is_grounded(text, chunks)
            else:
                state = run(question, agent)
                seconds = time.perf_counter() - started
                text, chunks = state["answer"], state["documents"]
                grounded = state["grounded"]
            save_result(
                {
                    "variant": variant,
                    "question": question,
                    "correct": is_correct(expected, text, chunks),
                    "grounded": grounded,
                    "seconds": round(seconds, 1),
                    "answer": text,
                }
            )
            print(f"  {variant:<9} {seconds:>6.0f} s  {question[:50]}")
    retriever.close()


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
    evaluate()
    summarize(load_results())
