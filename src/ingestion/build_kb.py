"""Articles + reviewed OCR text -> chunks with metadata -> two Qdrant collections -> test queries."""
import csv
import hashlib
import json
from pathlib import Path

from jsonschema import validate

from src.ingestion.chunkers import STRATEGIES
from src.ingestion.fetch_estjt import OUTPUT
from src.ingestion.ocr_images import OCR_DIR, ocr_image
from src.ingestion.sources import markdown_documents, pdf_documents

MODEL = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"  # prototype choice only
SCHEMA = Path("docs/CHUNK_METADATA_SCHEMA.json")
CHUNKS = Path("data/processed/chunks.jsonl")
REPORT = Path("reports/phase-0-vector-retrieval.csv")
QUERIES = [("چرا دو سکه با وزن و عیار یکسان قیمت متفاوت دارند؟", "سکه"),
           ("حباب طلا یعنی چی؟", "حباب"),
           ("در فاکتور طلا چه چیزهایی باید نوشته شود؟", "فاکتور"),
           ("چطور طلای تقلبی نخرم؟", "تقلبی"),
           ("مالیات بر ارزش افزوده طلافروشان چقدر است؟", "مالیات"),
           ("پایتخت فرانسه کجاست؟", "")]  # no answer in our sources


def sha(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def make_chunks(doc, strategy):
    chunker, overlap = STRATEGIES[strategy]
    source_id = doc.get("source_id", "estjt")
    document_id = f"{source_id}-" + sha(doc["url"])[:10]
    records = []
    for index, (text, start) in enumerate(chunker(doc["text"])):
        records.append({
            "chunk_id": f"{document_id}-{strategy}-{index:03d}-{sha(text)[:8]}",
            "document_id": document_id, "source_id": source_id, "source_uri": doc["url"],
            "source_title": doc["title"], "source_type": doc.get("source_type", "web_page"),
            "publisher": doc.get("publisher", "اتحادیه طلا و جواهر تهران"),
            "permission_status": doc.get("permission_status", "approved (obtained by instructor, as reported)"),
            "language": "fa", "retrieved_at": doc["retrieved_at"], "document_hash": sha(doc["text"]),
            "section_path": doc["title"], "chunk_index": index, "chunker_name": strategy,
            "chunker_version": "1", "chunk_size_chars": len(text), "overlap_chars": overlap,
            "published_at": doc.get("published"), "char_start": start,
            "char_end": None if start is None else start + len(text),
            "content_kind": doc.get("content_kind") or ("ocr_text" if doc.get("ocr_quality") else "text"),
            "table_id": doc.get("table_id"), "table_caption": doc.get("table_caption"),
            "table_headers": doc.get("table_headers"), "page": doc.get("page"), "ocr_method": "tesseract fas, human reviewed" if doc.get("ocr_quality") else None,
            "ocr_quality": doc.get("ocr_quality"), "text": text})
    return records


def load_documents():
    docs = [json.loads(line) for line in OUTPUT.read_text(encoding="utf-8").splitlines()]
    images = iter(sorted(OCR_DIR.glob("page*.jpg")))
    for doc in docs:
        if doc.get("needs_ocr"):
            image = next(images)
            doc["text"] = image.with_suffix(".reviewed.txt").read_text(encoding="utf-8")
            doc["ocr_quality"] = ocr_image(image)[1]
    return [d for d in docs if d["text"].strip()] + pdf_documents() + markdown_documents()


def main():
    from fastembed import TextEmbedding
    from qdrant_client import QdrantClient
    from qdrant_client.models import Distance, PointStruct, VectorParams

    schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
    documents = load_documents()
    model, client = TextEmbedding(MODEL), QdrantClient(path="qdrant_data")
    all_chunks, rows = [], []
    for strategy in STRATEGIES:
        chunks = [c for d in documents for c in make_chunks(d, strategy)]
        for chunk in chunks:
            validate(chunk, schema)
        vectors = [v.tolist() for v in model.embed([c["text"] for c in chunks])]
        name = f"kb_{strategy}"
        if client.collection_exists(name):
            client.delete_collection(name)  # rebuilt from chunks, nothing is lost
        client.create_collection(name, vectors_config=VectorParams(size=len(vectors[0]), distance=Distance.COSINE))
        client.upsert(name, points=[PointStruct(id=i, vector=v, payload=c)
                                    for i, (v, c) in enumerate(zip(vectors, chunks))])
        all_chunks += chunks
        print(f"{strategy}: {len(chunks)} chunks")
        for query, expected in QUERIES:
            hits = client.query_points(name, query=list(model.embed([query]))[0].tolist(), limit=3).points
            top = hits[0]
            found = next((i for i, h in enumerate(hits, 1) if expected and expected in h.payload["source_title"]), "")
            rows.append({"strategy": strategy, "model": MODEL, "query": query, "expected": expected,
                         "rank_of_expected_top3": found, "top1_title": top.payload["source_title"],
                         "top1_chunk_id": top.payload["chunk_id"], "top1_score": round(top.score, 3)})
            print(f"  rank={found or '-'} score={top.score:.3f} | {query}")
    sample = [c for c in all_chunks if c["chunk_index"] == 0]
    CHUNKS.with_name("chunks.sample.jsonl").write_text(
        "".join(json.dumps(c, ensure_ascii=False) + "\n" for c in sample), encoding="utf-8")
    CHUNKS.write_text("".join(json.dumps(c, ensure_ascii=False) + "\n" for c in all_chunks), encoding="utf-8")
    with open(REPORT, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    main()
