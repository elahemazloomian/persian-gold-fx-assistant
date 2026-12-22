from src.ingestion.ocr_images import parse_tsv

HEADER = "level\tpage_num\tblock_num\tpar_num\tline_num\tword_num\tleft\ttop\twidth\theight\tconf\ttext\n"


def row(line, conf, text):
    return f"5\t1\t1\t1\t{line}\t1\t0\t0\t1\t1\t{conf}\t{text}\n"


def test_words_are_grouped_into_lines_with_mean_confidence():
    text, confidence = parse_tsv(HEADER + row(1, 90, "الف") + row(1, 70, "ب") + row(2, 80, "ج"))
    assert text == "الف ب\nج" and confidence == 80.0


def test_no_words_means_zero_confidence():
    assert parse_tsv(HEADER + row(1, -1, "")) == ("", 0.0)
