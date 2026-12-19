# Decisions log

- Unknown unit is rejected, never converted: a 10x price error would be silent.
- We store our own retrieval time, because the site only shows a time of day.
- Stale means older than 15 minutes (exactly 15 is still allowed); tests include this boundary.
- Raw HTML snapshots stay out of git (data/raw is ignored): the site restricts copying its content.
- Prices come from crawling a single page per item, with our own bot name and no mass crawling (class decision; site terms and web service still to read).
- Missing or unknown data is reported as missing; the assistant never answers with a guessed number.
