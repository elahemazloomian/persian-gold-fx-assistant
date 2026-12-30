# Deployment (Linux)
Needs Docker with Compose, `~/groq_key`, and the embedding model in `~/fastembed-cache`.

    docker compose up -d --build
    curl --noproxy '*' -X POST http://127.0.0.1:8000/api/v1/ingest
    curl --noproxy '*' http://127.0.0.1:8000/health

The API uses the host network, so this Compose file is for Linux. The Gmail server (Node) is not inside the image: email-draft returns upstream_error there, and drafts are made from the host.
