from src.tools.chunking import split_sentences, chunk_text

TEXT = (
    "طلای ۲۴ عیار طلای خالص است. "
    "طلای ۱۸ عیار هفتاد و پنج درصد طلای خالص دارد، چون ۱۸ تقسیم بر ۲۴ برابر ۰٫۷۵ است. "
    "بقیه‌ی آلیاژ معمولاً از فلزهای دیگر مثل مس و نقره است. "
    "قیمت طلا در بازار هر روز تغییر می‌کند. "
    "اجرت دستمزد ساخت طلا و جواهر است و جدا از قیمت خود طلا حساب می‌شود. "
    "مثقال واحد وزن قدیمی است و حدود ۴٫۶ گرم است. "
    "قیمت نهایی یک زیورآلات از وزن، قیمت هر گرم، اجرت و سود فروشنده به دست می‌آید."

)

SHORT_TEXT = "الف است. ب است. ج است."
DROP_TEXT = "الف است. ب ب ب ب است. ج ج ج ج است."
LONG_SENTENCE = "ب ب ب ب ب ب ب ب ب ب است."
def test_no_sentence_is_lost():
    joined = " ".join(chunk_text(TEXT, 120, 1))
    for sentence in split_sentences(TEXT):
        assert sentence in joined

def test_overlap_repeats_the_last_sentence():
    chunks = chunk_text(SHORT_TEXT, 20, 1)
    last_sentence_of_first = split_sentences(chunks[0])[-1]
    assert chunks[1].startswith(last_sentence_of_first)

def test_overlap_is_dropped_when_it_does_not_fit():
    chunks = chunk_text(DROP_TEXT, 24, 1)
    assert chunks[1] == "ج ج ج ج است."
    assert all(len(chunk) <= 24 for chunk in chunks)

def test_single_long_sentence_stays_whole():
    chunks = chunk_text(LONG_SENTENCE, 20, 1)
    assert chunks == [LONG_SENTENCE]

def test_no_overlap_means_no_repetition():
    chunks = chunk_text(TEXT, 120, 0)
    sentences = [s for chunk in chunks for s in split_sentences(chunk)]
    assert len(sentences) == len(set(sentences))

def test_chunks_respect_the_max_length():
    for chunk in chunk_text(TEXT, 120, 1):
        assert len(chunk) <= 120
