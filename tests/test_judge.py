from src.rag.compare_prompts import parse_scores


def test_reads_the_last_valid_score_object():
    text = '<think>{"a":1}</think> {"correctness":2,"faithfulness":1,"citation":2,"persian":2}'
    assert parse_scores(text)["faithfulness"] == 1


def test_out_of_range_or_missing_scores_are_rejected():
    assert parse_scores('{"correctness":5,"faithfulness":1,"citation":2,"persian":2}') is None
    assert parse_scores("خوب بود") is None
