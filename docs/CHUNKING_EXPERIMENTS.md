# Chunking experiments
2026-12-25. Model: paraphrase-multilingual-MiniLM-L12-v2 (prototype). DEV questions with evidence: 10. Test split not used.

| chunker | title embedded | chunks | size min/median/max | redundancy | evidence cut | Recall@3 | Recall@5 | MRR@10 |
|---|---|---|---|---|---|---|---|---|
| fixed 350/60 | no | 64 | 86/350/350 | 0.19 | 1 (bm-011) | 0.5 | 0.5 | 0.463 |
| fixed 350/60 | yes | 64 | 86/350/350 | 0.19 | 1 | 0.5 | 0.5 | 0.411 |
| structure 350 | no | 70 | 26/274/350 | -0.003 | 1 (bm-003) | 0.7 | 0.7 | 0.567 |
| structure 350 | yes | 70 | 26/274/350 | -0.003 | 1 | 0.6 | 0.7 | 0.508 |

## Boundary and table examples
- Fixed chunks cut at character 350 even inside a word; 60 characters repeat (redundancy 19%).
- The table stays one structure chunk; every row repeats the column headers.

## Conclusion
Structure-aware without title is the current choice. Adding the title did not help, so that hypothesis is not supported here. One question equals 0.1, so differences are indicative only.
