import numpy as np
from fastembed import TextEmbedding

chunks = {
    "c1": "عیار نشان‌دهنده‌ی میزان طلای خالص در آلیاژ است.",
    "c2": "طلای ۱۸ عیار هفتاد و پنج درصد طلای خالص دارد.",
    "c3": "اجرت، دستمزد ساخت طلا و جواهر است.",
}

# A small multilingual model (only for learning, not the final choice)
model = TextEmbedding("sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2")

def embed(text):
    vector = list(model.embed([text]))[0]   # text -> list of numbers
    return vector / np.linalg.norm(vector)  # scale its length to 1

chunk_vectors = {cid: embed(text) for cid, text in chunks.items()}

for question in ["عیار طلا یعنی چی؟", "مزد کار زرگر چیه؟"]:
    q = embed(question)
    print("\nQuestion:", question)
    for cid, vec in chunk_vectors.items():
        # Dot product of unit vectors = cosine similarity (higher = closer)
        print(cid, round(float(np.dot(q, vec)), 3))
