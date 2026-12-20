import re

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
            # Sentences we would like to repeat at the start of the next card
            carry = current[-overlap_sentences:] if overlap_sentences else []
            # NEW: if the overlap plus the new sentence does not fit, drop the overlap
            if carry and len(" ".join(carry + [sentence])) > max_chars:
                carry = []
            current = carry
        current.append(sentence)
    if current:
        chunks.append(" ".join(current))
    return chunks
