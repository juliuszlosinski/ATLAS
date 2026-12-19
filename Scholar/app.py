"""Interfejs ATLAS Scholar w Streamlit."""

import html
import time
from collections import Counter

import streamlit as st
from langgraph.graph.state import CompiledStateGraph

import theme
from config import ANSWER_MODEL, EMBED_MODEL, JUDGE_MODEL
from graph import AgentState, build_agent, initial_state
from retriever import Retriever

EXAMPLES = [
    "How does CRAG evaluate retrieved documents?",
    "Czym są reflection tokens w Self-RAG?",
    "Jak RAGAS mierzy faithfulness?",
    "How does ReAct combine reasoning and acting?",
    "Who won the 2022 FIFA World Cup?",
]

st.set_page_config(
    page_title="ATLAS Scholar",
    page_icon=str(theme.LOGO_PATH),
    layout="wide",
)


@st.cache_resource
def load_retriever() -> Retriever:
    """Otwiera indeksy raz: lokalny Qdrant pozwala na jednego klienta."""
    return Retriever()


@st.cache_resource
def load_agent() -> CompiledStateGraph:
    """Buduje agenta raz i trzyma go w pamięci między pytaniami."""
    return build_agent(load_retriever())


def ask_agent(question: str) -> tuple[AgentState, float]:
    """Uruchamia agenta i pokazuje jego kroki na żywo."""
    started = time.perf_counter()
    shown = 0
    with st.status("Agent szuka, ocenia i sprawdza...", expanded=True) as box:
        for state in load_agent().stream(
            initial_state(question), stream_mode="values"
        ):
            for step in state["trace"][shown:]:
                box.write(f"`{step}`")
            shown = len(state["trace"])
        seconds = time.perf_counter() - started
        box.update(
            label=f"Gotowe w {seconds:.0f} s · kroki agenta: {shown}",
            state="complete",
            expanded=False,
        )
    return state, seconds


def show_answer(state: AgentState, seconds: float) -> None:
    """Odpowiedź, plakietki z wynikiem kontroli, źródła i kroki agenta."""
    st.markdown(state["answer"])
    verdict = (
        ("potwierdzona w źródłach", "ok")
        if state["grounded"]
        else ("kontrola nie potwierdziła wszystkich twierdzeń", "warn")
    )
    theme.chips(
        [
            verdict,
            (f"źródła: {len(state['documents'])}", ""),
            (f"wyszukiwania: {state['retrievals']}", ""),
            (f"{seconds:.0f} s", ""),
        ]
    )
    if state["documents"]:
        with st.expander(f"Źródła ({len(state['documents'])})"):
            for number, chunk in enumerate(state["documents"], start=1):
                st.markdown(
                    f'<div class="sc-source"><span class="meta">[{number}] '
                    f"{html.escape(chunk.source)}, s. {chunk.page}</span>"
                    f"<p>{html.escape(chunk.text)}</p></div>",
                    unsafe_allow_html=True,
                )
    with st.expander("Kroki agenta"):
        st.code("\n".join(state["trace"]), language=None)


def sidebar(retriever: Retriever) -> str | None:
    """Dokumenty w bazie, przykładowe pytania i modele."""
    with st.sidebar:
        st.subheader("Dokumenty w bazie")
        counts = Counter(chunk.source for chunk in retriever.chunks)
        for source, count in sorted(counts.items()):
            st.markdown(f"`{source}` · {count} fragmentów")

        st.subheader("Przykładowe pytania")
        chosen = None
        for example in EXAMPLES:
            if st.button(example, use_container_width=True):
                chosen = example

        st.subheader("Modele")
        st.markdown(
            f"`{ANSWER_MODEL}` odpowiedzi  \n"
            f"`{JUDGE_MODEL}` ocena i kontrola  \n"
            f"`{EMBED_MODEL}` embeddingi"
        )
        if st.button("Wyczyść rozmowę", use_container_width=True):
            st.session_state.history = []
    return chosen


theme.apply()
st.session_state.setdefault("history", [])
example = sidebar(load_retriever())

for item in st.session_state.history:
    with st.chat_message("user", avatar=":material/person:"):
        st.markdown(item["question"])
    with st.chat_message("assistant", avatar=":material/smart_toy:"):
        show_answer(item["state"], item["seconds"])

question = st.chat_input("Zadaj pytanie o publikacje...") or example
if question:
    with st.chat_message("user", avatar=":material/person:"):
        st.markdown(question)
    with st.chat_message("assistant", avatar=":material/smart_toy:"):
        state, seconds = ask_agent(question)
        show_answer(state, seconds)
    st.session_state.history.append(
        {"question": question, "state": state, "seconds": seconds}
    )
