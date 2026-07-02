---
name: GLOBAL-mlsp-201-002
domain: global
type: technique
evidence_count: 1
source_competitions:
- mlsp-2013-birds
status: candidate
created: '2026-04-29'
---

# Semi-supervised pseudo-labeling is highly effective on tiny datasets with pretrained models

SUCCESS: With only 258 training rows, adding semi-supervised pseudo-labeling (using soft predictions on test data as additional training signal) on top of the AST model improved AUC from 0.9281 to 0.9467 (+0.0186). The pretrained AST model was already confident enough on many test examples that the pseudo-labels provided genuine signal rather than noise. This technique is especially valuable when: (1) dataset is very small (<500 rows), (2) base model is a fine-tuned foundation model with strong priors, and (3) test set is comparable in size to training set.
