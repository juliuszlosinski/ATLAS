"""Agent ATLAS Scholar: graf LangGraph z oceną, przepisaniem i kontrolą."""

import sys
from typing import TypedDict

from langgraph.graph import END, START, StateGraph
from langgraph.graph.state import CompiledStateGraph

from config import ANSWER_MODEL, JUDGE_MODEL, MAX_GENERATIONS, MAX_RETRIEVALS
from ingest import Chunk
from llm import ask, ask_structured
from prompts import (
    ANSWER_PROMPT,
    CHECK_PROMPT,
    GRADE_PROMPT,
    NO_ANSWER,
    REWRITE_PROMPT,
    Check,
    Grade,
    Rewrite,
    format_context,
)
from retriever import Retriever


class AgentState(TypedDict):
    """Wszystko, co agent wie w danej chwili."""

    question: str
    query: str
    documents: list[Chunk]
    answer: str
    grounded: bool
    retrievals: int
    generations: int
    trace: list[str]


def build_agent(retriever: Retriever) -> CompiledStateGraph:
    """Składa graf agenta: węzły, krawędzie i warunki."""

    def retrieve(state: AgentState) -> dict:
        """Wyszukuje fragmenty dla bieżącego zapytania."""
        documents = retriever.search(state["query"])
        step = f"retrieve: '{state['query']}' -> {len(documents)} fragm."
        return {
            "documents": documents,
            "retrievals": state["retrievals"] + 1,
            "trace": state["trace"] + [step],
        }

    def grade(state: AgentState) -> dict:
        """Zostawia tylko fragmenty, które pomagają odpowiedzieć."""
        relevant = [
            chunk
            for chunk in state["documents"]
            if ask_structured(
                JUDGE_MODEL,
                GRADE_PROMPT.format(
                    question=state["question"], text=chunk.text
                ),
                Grade,
            ).relevant
        ]
        step = f"grade: {len(relevant)}/{len(state['documents'])} trafnych"
        return {"documents": relevant, "trace": state["trace"] + [step]}

    def rewrite(state: AgentState) -> dict:
        """Przepisuje zapytanie, gdy wyszukiwanie nic nie dało."""
        new_query = ask_structured(
            JUDGE_MODEL,
            REWRITE_PROMPT.format(
                question=state["question"], query=state["query"]
            ),
            Rewrite,
        ).query
        step = f"rewrite: '{new_query}'"
        return {"query": new_query, "trace": state["trace"] + [step]}

    def generate(state: AgentState) -> dict:
        """Pisze odpowiedź z cytatami na podstawie fragmentów."""
        if state["documents"]:
            prompt = ANSWER_PROMPT.format(
                no_answer=NO_ANSWER,
                context=format_context(state["documents"]),
                question=state["question"],
            )
            text = ask(ANSWER_MODEL, prompt)
        else:
            text = NO_ANSWER
        return {
            "answer": text,
            "generations": state["generations"] + 1,
            "trace": state["trace"] + ["generate"],
        }

    def check(state: AgentState) -> dict:
        """Sprawdza, czy każde twierdzenie odpowiedzi ma źródło."""
        if NO_ANSWER in state["answer"]:
            return {"grounded": True, "trace": state["trace"] + ["check: -"]}
        verdict = ask_structured(
            JUDGE_MODEL,
            CHECK_PROMPT.format(
                context=format_context(state["documents"]),
                answer=state["answer"],
            ),
            Check,
        )
        step = f"check: {'OK' if verdict.grounded else verdict.reason}"
        return {
            "grounded": verdict.grounded,
            "trace": state["trace"] + [step],
        }

    def after_grade(state: AgentState) -> str:
        """Decyduje: odpowiadamy czy szukamy jeszcze raz."""
        if state["documents"] or state["retrievals"] >= MAX_RETRIEVALS:
            return "generate"
        return "rewrite"

    def after_check(state: AgentState) -> str:
        """Decyduje: kończymy czy piszemy odpowiedź od nowa."""
        if state["grounded"] or state["generations"] >= MAX_GENERATIONS:
            return END
        return "generate"

    graph = StateGraph(AgentState)
    graph.add_node("retrieve", retrieve)
    graph.add_node("grade", grade)
    graph.add_node("rewrite", rewrite)
    graph.add_node("generate", generate)
    graph.add_node("check", check)

    graph.add_edge(START, "retrieve")
    graph.add_edge("retrieve", "grade")
    graph.add_conditional_edges("grade", after_grade, ["generate", "rewrite"])
    graph.add_edge("rewrite", "retrieve")
    graph.add_edge("generate", "check")
    graph.add_conditional_edges("check", after_check, ["generate", END])

    return graph.compile()


def initial_state(question: str) -> AgentState:
    """Stan na starcie: samo pytanie, puste listy i zerowe liczniki."""
    return {
        "question": question,
        "query": question,
        "documents": [],
        "answer": "",
        "grounded": False,
        "retrievals": 0,
        "generations": 0,
        "trace": [],
    }


def run(question: str, agent: CompiledStateGraph) -> AgentState:
    """Uruchamia agenta dla jednego pytania i zwraca stan końcowy."""
    return agent.invoke(initial_state(question))


if __name__ == "__main__":
    question = " ".join(sys.argv[1:]) or "What are reflection tokens?"
    retriever = Retriever()
    state = run(question, build_agent(retriever))
    retriever.close()
    print(state["answer"], "\n")
    for step in state["trace"]:
        print(" -", step)
