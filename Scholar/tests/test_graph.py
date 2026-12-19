import graph
from ingest import Chunk
from prompts import NO_ANSWER, Check, Grade, Rewrite

CHUNK = Chunk(
    0, "self_rag", 4, "Reflection tokens let the model judge itself."
)


class FakeRetriever:
    """Wyszukiwarka-atrapa: nic nie liczy, zwraca gotowe fragmenty."""

    def __init__(self, results):
        self.results = results
        self.queries = []

    def search(self, query):
        self.queries.append(query)
        return self.results


def fake_models(monkeypatch, relevant=True, grounded=True):
    """Podmienia modele językowe na atrapy z ustalonymi odpowiedziami."""

    def fake_ask_structured(model, prompt, schema):
        if schema is Grade:
            return Grade(relevant=relevant)
        if schema is Rewrite:
            return Rewrite(query="reflection tokens self-rag")
        return Check(reason="test", grounded=grounded)

    monkeypatch.setattr(graph, "ask", lambda model, prompt: "Answer [1].")
    monkeypatch.setattr(graph, "ask_structured", fake_ask_structured)


def test_relevant_documents_give_grounded_answer(monkeypatch):
    fake_models(monkeypatch)
    state = graph.run(
        "What are reflection tokens?",
        graph.build_agent(FakeRetriever([CHUNK])),
    )
    assert state["answer"] == "Answer [1]."
    assert state["grounded"]
    assert state["retrievals"] == 1


def test_irrelevant_documents_trigger_rewrite_then_no_answer(monkeypatch):
    fake_models(monkeypatch, relevant=False)
    retriever = FakeRetriever([CHUNK])
    state = graph.run("Who won the World Cup?", graph.build_agent(retriever))
    assert retriever.queries == [
        "Who won the World Cup?",
        "reflection tokens self-rag",
    ]
    assert state["answer"] == NO_ANSWER


def test_ungrounded_answer_is_generated_again(monkeypatch):
    fake_models(monkeypatch, grounded=False)
    state = graph.run(
        "What are reflection tokens?",
        graph.build_agent(FakeRetriever([CHUNK])),
    )
    assert state["generations"] == graph.MAX_GENERATIONS
