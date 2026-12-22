"""Two chunkers to compare: fixed size with overlap, and structure-aware (keeps lines together)."""
from src.tools.chunking import chunk_text

MAX_CHARS = 350  # the small embedding model reads only about 128 tokens
OVERLAP = 60


def fixed_chunks(text, size=MAX_CHARS, overlap=OVERLAP):
    text = " ".join(text.split())
    chunks, start = [], 0
    while start < len(text):
        chunks.append((text[start:start + size], start))
        if start + size >= len(text):
            break
        start += size - overlap
    return chunks


def structure_chunks(text, size=MAX_CHARS):
    """Pack whole lines (paragraphs, list items). A too-long line is cut by sentences,
    and a too-long sentence by fixed size."""
    pieces = []
    for line in filter(None, (l.strip() for l in text.split("\n"))):
        for part in [line] if len(line) <= size else chunk_text(line, size, 0):
            pieces += [part] if len(part) <= size else [c for c, _ in fixed_chunks(part, size, 0)]
    chunks, current = [], ""
    for piece in pieces:
        if current and len(current) + 1 + len(piece) > size:
            chunks.append((current, None))
            current = ""
        current = f"{current}\n{piece}" if current else piece
    return chunks + ([(current, None)] if current else [])


STRATEGIES = {"fixed": (fixed_chunks, OVERLAP), "structure": (structure_chunks, 0)}
