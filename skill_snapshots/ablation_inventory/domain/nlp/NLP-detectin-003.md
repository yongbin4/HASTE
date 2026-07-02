---
name: NLP-detectin-003
domain: nlp
type: technique
evidence_count: 1
source_competitions:
- detecting-insults-in-social-commentary
status: domain
created: '2026-04-16'
---

# NLP-detectin-003

# On small text datasets (a few thousand rows), scaling the backbone or adding heterogeneous ensembles tends to backfire

When the labeled training set is small (order of a few thousand examples), moving from a base-sized transformer to a large variant often degrades performance due to overfitting and optimization instability. Heterogeneous ensembles that combine a strong transformer with much weaker members (classical n-gram models, off-domain pretrained classifiers) also frequently hurt because the weak members drag down calibrated predictions. Prefer a well-tuned base-sized model with same-family ensembling or seed averaging.
