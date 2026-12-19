from retriever import reciprocal_rank_fusion


def test_rrf_prefers_documents_high_in_both_rankings():
    keyword = [1, 2, 3]
    vector = [3, 1, 4]
    assert reciprocal_rank_fusion([keyword, vector])[0] == 1


def test_rrf_keeps_documents_found_by_one_search():
    assert set(reciprocal_rank_fusion([[1], [2]])) == {1, 2}
