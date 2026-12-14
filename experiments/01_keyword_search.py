# Three tiny "chunks" of knowledge, each with an ID (used for citations)
chunks = {
    "c1": "عیار نشان‌دهنده‌ی میزان طلای خالص در آلیاژ است.",
    "c2": "طلای ۱۸ عیار هفتاد و پنج درصد طلای خالص دارد.",
    "c3": "اجرت، دستمزد ساخت طلا و جواهر است.",
}

def to_words(text):
    # Remove punctuation, then split into a set of unique words
    for mark in ["،", ".", "؟"]:
        text = text.replace(mark, "")
    return set(text.split())

def search(question):
    q_words = to_words(question)
    for chunk_id, text in chunks.items():
        # "&" keeps only the words found in both sets
        score = len(q_words & to_words(text))
        print(chunk_id, "score =", score)

for question in ["عیار طلا یعنی چی؟", "دستمزد ساخت چقدره؟", "مزد کار زرگر چیه؟"]:
    print("\nQuestion:", question)
    search(question)
