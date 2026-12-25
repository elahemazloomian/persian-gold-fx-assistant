# Prompt design rationale (system-v1)
The matrix is in reports/phase-3-prompt-matrix.csv. Prompt rules are not access control; citation and format rules are also enforced in code.

- Role/scope: live rates, calculation and listings belong to other tools, so the model is told not to do them.
- Grounding: financial facts change and must come from retrieved text.
- Citations: chunk IDs let a reviewer trace each answer.
- Answerability: no answer is better than a confident wrong one.
- Persian style: short answers, units kept as in the source (rial and toman differ tenfold).
- Output format: JSON lets code validate the reply.
- Untrusted text: crawled pages may contain instructions.

## Observed gaps of v1 (to fix in system-v2)
1. A special case was given as the general definition (demo question about "حباب طلا": the source covers only the negative bubble).
2. A hedge was dropped (bm-007: "especially above 150,000,000 rial" became a strict threshold).
3. A small unsupported clause was added (bm-001).
