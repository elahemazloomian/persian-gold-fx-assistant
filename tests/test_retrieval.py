from src.rag.compare_retrieval import BM25, rrf, tokens


def test_tokens_unify_arabic_letters_digits_and_half_space():
    assert tokens("سكه‌ي ۱۴۰۳") == ["سکهی", "1403"]


def test_bm25_puts_the_matching_text_first_and_skips_the_rest():
    assert BM25(["مالیات طلا", "هوا سرد است"]).rank("مالیات") == [0]


def test_rrf_prefers_what_both_lists_rank_high():
    assert rrf([[1, 2, 3], [2, 3, 1]])[0] == 2
