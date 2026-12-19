# Problems log

1. Push rejected: GitHub does not accept account passwords. Fix: use a personal access token.
2. A token file (git_key) was inside the project folder. Fix: moved it to the home folder, restricted permissions, never committed.
3. A duplicate file had a trailing space in its name. Fix: compared with cmp, removed the copy.
4. Embedding model download failed: proxy URL used "socks://", which Python does not know. Fix: socks5:// plus httpx[socks]. The setting lasts one terminal only, so an alias (goldproxy) was added.
5. Keyword search found nothing for a question with synonyms. Fix: semantic search with embeddings.
6. Unit parsing returned None, price and time worked. Cause: the label span contains a decorative <i> tag, so it has two children and BeautifulSoup .string returns None. Confirmed with grep (line 4853 of the saved page). Fix: search the whole h3 line instead of a bare text node.
7. The TGJU page footer says copying content needs written consent. Status: terms and web service pages still to read.
8. The price changed between runs and the page gives only a time of day. Decision: always store our own retrieval time.
