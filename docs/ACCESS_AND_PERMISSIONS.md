# Access and Permissions (Phase 0)

Last updated: 2026-12-20. Status words: CONFIRMED = I saw it myself and have evidence in the repo; PENDING = waiting for the instructor; UNKNOWN = not checked yet.

## 1. Rules I follow
- Crawl only URLs and routes covered by the instructor's permission coordination.
- One page per request, own bot name, no mass crawling, respect rate limits, no personal data.
- Raw HTML is never committed (git-ignored). Only parsed values, hashes and metadata are kept.
- A rate shown by a source is a source-reported rate, not a personal quote or appraisal.
- Divar asking prices are in Toman, are not official rates, and are never presented as a valuation.
- The assistant never contacts sellers, shows phone numbers, negotiates, buys or trades.
- Gmail: DRAFT creation only after explicit user confirmation. No reading, no sending, no deleting.
- Secrets (GitHub token, Google OAuth files) live outside the repo (`~/git_key`, future credential folder) and are git-ignored.

## 2. Source register summary
Full list: `docs/SOURCE_REGISTER.csv`.

| Source | Planned use | Access route | robots.txt check | Written permission | Status |
|---|---|---|---|---|---|
| TGJU profile pages (dollar, euro, geram18) | Latest rates | Own crawler, one page per request | Allowed for /currency, /gold-chart, /profile/price_dollar_rl; crawler run-time check passed for price_eur and geram18 on 2026-12-20 | PENDING. Page footer says copying content needs written consent. Terms and web-service pages NOT read yet | PENDING |
| TGJU list pages | Find profile slugs | Same | Allowed (/currency, /gold-chart) | PENDING | PENDING |
| Estjt /price/ | Reference gold rates | Own crawler | Allowed for /price/ in one check; robots.txt was unreachable for another tool | PENDING | PENDING |
| Estjt notices and articles | Knowledge base text | Not chosen yet | UNKNOWN | PENDING | NOT STARTED |
| Divar MCP | User-requested listings | POST to the MCP endpoint, read-only | Not applicable | Public tool, no key, about 20 requests/min | CONFIRMED (tools/list works) |
| Gmail MCP (GongRzhe) | Draft creation only | Local MCP server with Google OAuth | Not applicable | Instructor-chosen. Needs test account and key file | UNKNOWN (not tried) |

Note: robots.txt only says what bots may fetch. It does not give permission to copy or reuse content.

## 3. Open permission questions for the instructor
1. Which exact TGJU and Estjt pages are approved?
2. Crawling or an official web service for prices? (class decision so far: crawling)
3. May fixtures be used if a site refuses access?
4. How to connect Gmail and which test account to use?

## 4. If access is refused
Use the instructor-approved timestamped fixture, mark it as a fixture in every record and report, and document the substitution in `docs/PHASE0_FEASIBILITY.md`.
