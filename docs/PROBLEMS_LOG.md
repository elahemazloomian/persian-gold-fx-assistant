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
