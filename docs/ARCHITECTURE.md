# Architecture

Editable diagram: `images/Project-Definition4-conceptual-architecture.mmd` (SVG next to it).

## Flow
```mermaid
flowchart TD
  U["User question (Persian)"] --> R{"Router: rules / LLM / Jev"}
  R -->|knowledge| RET["Retriever: Qdrant + reranker"]
  RET --> GEN["Answer from retrieved chunks, with citations"]
  R -->|quote| RATE["Rate extractor (TGJU / Estjt / fixture)"]
  R -->|calculation| CALC["Deterministic calculator"]
  R -->|Divar| DIV["Divar MCP search (read-only)"]
  R -->|unclear| CLAR["Ask for clarification"]
  R -->|out of scope| ABST["Abstain or explain limit"]
  GEN --> OUT["Answer: source, time, warnings"]
  RATE --> OUT
  CALC --> OUT
  DIV --> OUT
  OUT -.->|only if user confirms| GM["Gmail MCP: create draft"]
```

## Components and repo paths
| Component | Job | Path |
|---|---|---|
| Router | Pick one route per question | `src/router/` (Phase 1) |
| Ingestion and chunking | Clean text, make chunks with metadata | `src/ingestion/`, `src/tools/chunking.py` |
| Vector store | Qdrant collection with source and chunk IDs | `qdrant_data/` (git-ignored) |
| Rate extractor | Price, unit, volume unit, source, times, warnings | `src/tools/rate_extractor.py` plus parser, freshness, site-time modules |
| Calculator | Validated inputs only | `src/tools/` (Phase 5) |
| Divar and Gmail | MCP clients, read-only and draft-only | `src/tools/` (Phase 5) |
| Service | FastAPI, cache, Docker | `src/api/` (Phase 6) |

## Trust boundaries
- Web pages and listings are untrusted data. They never act as instructions.
- Secrets stay outside the repo.
- Gmail has one allowed action: create a draft after user confirmation.

## Failure policy
Missing, stale or ambiguous data produces a warning or an abstention, never a guess.
