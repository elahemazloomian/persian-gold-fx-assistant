# API examples
Base: http://127.0.0.1:8000 (interactive page: /docs)

| Endpoint | Body |
|---|---|
| POST /api/v1/chat | {"question": "عیار طلا یعنی چه؟"} |
| POST /api/v1/quote | {"asset": "geram18"} |
| POST /api/v1/calculate | {"operation": "vat", "inputs": {"wage_toman": 3000000, "profit_toman": 1000000, "vat_percent": 10}} |
| POST /api/v1/divar/search | {"query": "دستبند طلا", "city": "تهران", "limit": 3} |
| POST /api/v1/email-draft | {"to": ["test@example.com"], "subject": "s", "body": "b", "confirm": true} |
| POST /api/v1/ingest | (empty) |
| GET /health | |
