# MCP integration (Phase 5)

## Parts
| Part | File | Transport |
|---|---|---|
| Our MCP server: get_quote, calculate | src/mcp_server/server.py | stdio |
| Divar MCP (third party, read-only, search_ads only) | src/tools/divar.py | Streamable HTTP |
| Gmail MCP (GongRzhe 1.1.11, draft_email only) | src/host/gmail_draft.py | stdio |
| Host | src/host/host.py | - |

## Flow
question -> LLM router -> model proposes tool and arguments -> Host checks route/tool table, JSON Schema and number grounding -> tool runs -> response checked against schema -> answer built from the structured result only.

## Safety rules
- A route allows one tool. Gmail is not reachable from a question: only the `draft` command, after a typed confirmation.
- Numbers in a calculation must appear in the question.
- Divar: no thumbnails or contact actions, mobile numbers removed from titles, prices labelled as asking prices.
- Fixtures are artificial and always labelled; `mode=live` never falls back.
- Gmail permission: only gmail.compose. Google has no draft-only permission, so compose could also send; the Host allowlist is the control.

## Router choice
The Host uses gpt-oss-120b on Groq (DEV accuracy 0.944, same provider as the generator). Jev measured 0.917. The difference is small and not significant on 36 cases.

## Run
    PYTHONPATH=. python -m src.host.host ask "question"
    PYTHONPATH=. python -m src.host.run_phase5
    PYTHONPATH=. python -m src.host.host draft --to TEST@gmail.com --subject "..." --body "..."

## Not yet verified
Live TGJU pages for euro and gold through this code, live Divar search_ads response, Gmail sign-in and draft.
