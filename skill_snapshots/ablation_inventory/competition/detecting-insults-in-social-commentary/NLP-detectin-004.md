---
name: NLP-detectin-004
domain: nlp
type: technique
evidence_count: 1
source_competitions:
- detecting-insults-in-social-commentary
status: candidate
created: '2026-04-16'
---

# TAPT (task-adaptive MLM pretraining) is high-variance — works on some backbones, breaks others

Same technique, two outcomes: continued-MLM pretraining on train+test comments collapsed DeBERTa-v3-base to 0.5000 AUC, but on toxic-bert it gave +0.0035 (0.9394 → 0.9429, kept). The likely cause is mismatched tokenizer/objective between DeBERTa's replaced-token-detection pretraining and naive MLM continuation; toxic-bert is a standard BERT MLM model so MLM continuation composes cleanly. Lesson: before running TAPT, verify the backbone's pretraining objective matches your continuation objective, and always sanity-check that the MLM stage's loss is decreasing and the downstream head still trains. Don't assume a generic 'TAPT helps' prior.
