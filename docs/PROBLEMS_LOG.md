# Problems log

1. Push rejected: GitHub does not accept account passwords. Fix: use a personal access token.
2. A token file (git_key) was inside the project folder. Fix: moved it to the home folder, restricted permissions, never committed.
3. A duplicate file had a trailing space in its name. Fix: compared with cmp, removed the copy.
4. Embedding model download failed: proxy URL used "socks://", which Python does not know. Fix: socks5:// plus httpx[socks]. The setting lasts one terminal only, so an alias (goldproxy) was added.
5. Keyword search found nothing for a question with synonyms. Fix: semantic search with embeddings.
6. Unit parsing returned None, price and time worked. Cause: the label span contains a decorative <i> tag, so it has two children and BeautifulSoup .string returns None. Confirmed with grep (line 4853 of the saved page). Fix: search the whole h3 line instead of a bare text node. Tools used: grep -n -B3 -A3 (search a file, show line numbers and 3 lines of context), sed -i (replace text inside a file).
7. The TGJU page footer says copying content needs written consent. Status: terms and web service pages still to read.
8. The price changed between runs and the page gives only a time of day. Decision: always store our own retrieval time.
9. Live test showed a gap: the staleness check only measures the age of OUR copy, but the site time (19:59:58) was from the previous evening, about 14 hours old, and no warning appeared. Cause: the site gives a time of day without a date. Next step: if the site time is later than the current Tehran time, it must be from a previous day, so warn.
12. Site time repeats daily: the same time of day (about 19:59) appeared in the morning and in the evening, so after that hour we cannot tell today from yesterday. The warning only gives a MINIMUM age and can understate it. Guess (not confirmed): the site stores a daily closing quote. Idea for later: read a date from the archive table on the page.
    Elahe's hypothesis (not confirmed): the site does its last price update around 20:00 and then stops. To check: compare with the dated archive table on the page.

## Problem 13: site shows a date instead of a time (2026-12-20)
- What happened: at about 09:24 Tehran time the "last trade" cell of all three pages showed a date (28 Azar) with no time of day. The parser returned site_time_check = unknown and warned.
- How we found it: the first full crawl report (reports/phase-0-rate-extraction.csv).
- Fix for now: none needed for safety (the answer says it could not check). Planned: read the Persian date and compare it with today's Tehran date.
- Lesson: the site has at least two formats (time only, date only). When is each shown? Still unconfirmed.

## Problem 14: duplicate source row crawled twice (2026-12-20)
- What happened: the euro page was fetched twice and appeared twice in the CSV and the crawl records, with the same content hash.
- How we found it: two identical lines in the crawl output.
- Fix: removed the duplicate row from docs/SOURCE_REGISTER.csv.
- Lesson: the register controls the crawler, so a duplicate row means a duplicate request. Check the register after editing it.

## Problem 20: a malformed key file could leak the key (2026-12-22)
- What: with a URL on a second line, the httpx error message contains the whole header, key included.
- How found: Claude reproduced it in a sandbox with a fake key and a local server.
- Fix: read_key validates the key and raises BadKey without the content; new test.
- Lesson: error messages can carry secrets; validate secrets before using them.
- Note: our first shell check also flagged a good key because it ends with "=". The check was too strict.

## Problem 21: an article with 0 characters was reported as OK (2026-12-22)
- How found: output of fetch_estjt (invoice article: 0 chars).
- Cause: no check for empty text. Why the page has no text is not yet known.
- Fix: pending (mark empty text as a failure).
- Lesson: a successful request is not the same as usable content.
- Problem 21 update: the page is a single scanned image. Fixed: status NEEDS_OCR or EMPTY instead of OK.

## Problem 22: OCR dropped a list item and the last lines (2026-12-22)
- How found: comparing the text with the image. Missing: one bullet and the sentence with the 150,000,000 rial threshold.
- Cause: unknown. Mean confidence was 83, so confidence did not reveal missing text.
- Fix: text transcribed from the image with Claude's help, to be checked by Elahe.
- Lesson: OCR confidence does not measure completeness; a visual review is required.

## Problem 23: Persian text from the PDF came out reversed (2026-12-25)
- How found: test extraction with pdfplumber.
- Cause: text is returned in visual order. Fix: reverse Persian cells, keep digit runs.
- Open limit: the lam-alef ligature can be swapped; the table caption is typed by us.

## Problem 24: model download looked stuck (2026-12-25)
- The bar counts files (5/6); the last file is about 2.2 GB. The run was stopped with Ctrl+C and started again with HF_HUB_DISABLE_XET=1; it finished.
## Problem 25: special case given as general definition (2026-12-25)
- Demo answer defined the bubble as the negative bubble. Citation check passed. Open; to fix in system-v2.
## Problem 26: judge returned no valid scores for 5 answers (2026-12-29)
- Those answers are unscored; prompts are compared on the 16 questions scored in both. Cause not investigated.
## Problem 27: general "bubble" question still answered wrongly (bm-047)
- Both prompts answer instead of abstaining. Open.
