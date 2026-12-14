import json
from fastembed import TextEmbedding
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct

# Read one JSON record per line
with open("data/processed/phase0-vector-kb.sample.jsonl", encoding="utf-8") as f:
    records = [json.loads(line) for line in f if line.strip()]

model = TextEmbedding("sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2")
vectors = list(model.embed([r["text"] for r in records]))

client = QdrantClient(path="qdrant_data")  # local folder, no server needed
name = "gold_kb"

if not client.collection_exists(name):
    client.create_collection(
        name,
        vectors_config=VectorParams(size=len(vectors[0]), distance=Distance.COSINE),
    )

# A "point" = id + vector + extra info (payload)
points = [
    PointStruct(id=i, vector=v.tolist(), payload=r)
    for i, (r, v) in enumerate(zip(records, vectors))
]
client.upsert(name, points=points)  # insert or update

question = "مزد کار زرگر چیه؟"
q = list(model.embed([question]))[0].tolist()
for hit in client.query_points(name, query=q, limit=2).points:
    print(hit.payload["chunk_id"], round(hit.score, 3), hit.payload["text"])

client.close()
