# Data & AI Engineer assessment — entities from 20 Persian documents

## How to run

```
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt     # only pymupdf (used to read PDFs)
python3 run.py corpus/
```

Running it twice gives the same result: `raw/` is overwritten and `entities.db` is dropped and rebuilt from `raw/` every time, so nothing is duplicated.

## What the program does

1. **Reads** the files in `corpus/`: `.txt` (plain text), `.docx` (XML read with the standard library), `.pdf` (pymupdf, then Unicode NFKC), and `.xls` (it is really an HTML page, read with `html.parser`).
2. **Raw layer** — `raw/doc_XX.json`, one file per document. Each record keeps the text exactly as it appears in the file (original spelling, original digits), its type, and its `position` (character offset in the text the program read). Nothing is cleaned or merged here. For PDFs the position refers to the NFKC-normalised text, not to the PDF.
3. **SQL layer** — `entities.db` (SQLite), built only from `raw/`. Cleaning is done here: Arabic ي/ك are mapped to Persian ی/ک, Persian and Arabic digits to ASCII, Jalali dates to `YYYY-MM-DD`. The cleaning is used for matching and keys only; the raw layer keeps the original.

## Tables

| Table | One row is | Why |
|---|---|---|
| `organisations(national_id)` | one organisation, keyed on its 11-digit national ID | the ID is what joins different spellings of one company |
| `org_names(org_id, name, doc)` | one spelling of an organisation's name in one document | the brief wants every spelling kept (for example Kian / Athel / Athl share ID 10101548510) |
| `people(national_code, name)` | one person, keyed on the 10-digit national code | the code joins one person across documents |
| `relations(person_code, org_id, doc)` | a person connected to an organisation according to a document | the "who is connected to whom" table |
| `roles(person_code, org_id, doc, role, represents)` | the role of that person (chair, member, CEO, alternate auditor...) and the company they represent, as text | roles are kept separate because one person can have two roles in one document |
| `dates(doc, raw_text, iso_date, position)` | one date found in a document | one row per occurrence; there is no meaning label yet (meeting, permit, publication) |
| `amounts(org_id, doc, raw_text, number, rial, position)` | one amount with a unit | `rial` is the value converted to rial; `org_id` is empty when the document has no company ID |

IDs are stored as text so leading zeros are kept.

### Example queries

People who appear in more than one organisation (one `SELECT`):

```sql
SELECT p.national_code, p.name, COUNT(DISTINCT r.org_id) AS n
FROM relations r JOIN people p ON p.national_code = r.person_code
GROUP BY p.national_code HAVING n > 1;
```

Result on the corpus: Mansour Soltani (0035385121), in doc_19 and doc_20.

Every spelling of one company's name:

```sql
SELECT name, doc FROM org_names WHERE org_id = '10101548510';
```

## Simplifications and limits (details in CHECK.md)

- The organisation of a document is the first company national ID in it. Every person code in that document is linked to it. Represented companies are kept as text in `roles.represents`.
- People read from PDFs have no row in `relations`, because company IDs are not extracted from PDFs.
- `doc_08.pdf` is a scanned image and is not processed (no OCR). `doc_03.xls` has no company, so it is not tied to one; only its dates are extracted.
- Names are found by rules (regex), not by a model. A 2-digit year (for example `31/6/94`) is read as 13xx, which is an assumption.

## Process record

`UNDERSTANDING.md` (written and committed before any code), `DECISIONS.md` (dated log), `CHECK.md` (per-file review), `ai-chats/` (AI conversations), and the Git history.
