from evaluate import is_correct, load_results, save_result
from ingest import Chunk
from prompts import NO_ANSWER

CHUNKS = [Chunk(0, "crag", 1, "text")]


def test_answer_from_expected_paper_is_correct():
    assert is_correct("crag", "Answer [1].", CHUNKS)
    assert not is_correct("rag", "Answer [1].", CHUNKS)


def test_refusal_is_correct_only_without_expected_paper():
    assert is_correct(None, NO_ANSWER, [])
    assert not is_correct("crag", NO_ANSWER, CHUNKS)
    assert not is_correct(None, "Argentina won.", CHUNKS)


def test_saved_results_can_be_read_back(tmp_path):
    path = tmp_path / "results.csv"
    row = {
        "variant": "agent",
        "question": "What is CRAG?",
        "correct": False,
        "grounded": True,
        "seconds": 1.5,
        "answer": 'Line one,\n"line two"',
    }
    save_result(row, path)
    save_result(row, path)
    assert load_results(path) == [row, row]
