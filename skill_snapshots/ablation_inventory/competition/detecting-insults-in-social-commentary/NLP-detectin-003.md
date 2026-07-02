---
name: NLP-detectin-003
domain: nlp
type: technique
evidence_count: 1
source_competitions:
- detecting-insults-in-social-commentary
status: candidate
created: '2026-04-16'
---

# On small NLP datasets (~4K rows), scaling up the backbone and heterogeneous ensembling both backfire hard

Three scale/ensemble attempts all underperformed: DeBERTa-large vs base (-0.0033), base + char/word n-gram ensemble (-0.0010), and the worst — ensembling toxic-bert with DeBERTa-large produced 0.8132 and 0.8174 (-0.12 from the ~0.94 single model). The catastrophic ensemble drops suggest the two models had very different probability calibrations, so naive mean/rank averaging dragged the stronger model down rather than denoising it. Rule of thumb for <5K-row NLP: stick with one well-tuned base-size transformer; only ensemble models of comparable standalone score, and check calibration (or use stacking) before averaging.
