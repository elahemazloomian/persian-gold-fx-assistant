import re

# Made-up sample text for learning (not an approved source)
TEXT = (
    "طلای ۲۴ عیار طلای خالص است. "
    "طلای ۱۸ عیار هفتاد و پنج درصد طلای خالص دارد، چون ۱۸ تقسیم بر ۲۴ برابر ۰٫۷۵ است. "
    "بقیه‌ی آلیاژ معمولاً از فلزهای دیگر مثل مس و نقره است. "
    "قیمت طلا در بازار هر روز تغییر می‌کند. "
    "اجرت دستمزد ساخت طلا و جواهر است و جدا از قیمت خود طلا حساب می‌شود. "
    "مثقال واحد وزن قدیمی است و حدود ۴٫۶ گرم است. "
    "قیمت نهایی یک زیورآلات از وزن، قیمت هر گرم، اجرت و سود فروشنده به دست می‌آید."
)

def split_sentences(text):
    # Cut after a period or a Persian question mark followed by spaces
    parts = re.split(r"(?<=[.!؟])\s+", text.strip())
    return [p for p in parts if p]

def chunk_text(text, max_chars=120, overlap_sentences=1):
    sentences = split_sentences(text)
    chunks, current = [], []
    for sentence in sentences:
        # If adding this sentence makes the card too long, close the card
        if current and len(" ".join(current + [sentence])) > max_chars:
            chunks.append(" ".join(current))
            # Start the next card with the last sentence(s) of this one (overlap)
            current = current[-overlap_sentences:] if overlap_sentences else []
        current.append(sentence)
    if current:
        chunks.append(" ".join(current))
    return chunks

for number, chunk in enumerate(chunk_text(TEXT), start=1):
    print(f"--- chunk {number} ({len(chunk)} characters) ---")
    print(chunk)
