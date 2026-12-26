from ingest import clean, split, tokenize


def test_clean_joins_hyphenated_words_and_spaces():
    text = "Large lan-\nguage   models\n\nare  agen-\nts."
    assert clean(text) == "Large language models are agents."


def test_clean_replaces_ligatures():
    assert clean("a good \ufb01t for x\u00b2") == "a good fit for x2"


def test_split_respects_size_and_overlap():
    text = " ".join(f"word{number}" for number in range(300))
    pieces = split(text, size=100, overlap=20)
    assert all(len(piece) <= 100 for piece in pieces)
    assert pieces[0].split()[-1] in pieces[1]


def test_split_short_text_gives_one_piece():
    assert split("short text", size=100, overlap=20) == ["short text"]


def test_tokenize_lowercases_and_drops_punctuation():
    assert tokenize("Self-RAG, CRAG!") == ["self", "rag", "crag"]
