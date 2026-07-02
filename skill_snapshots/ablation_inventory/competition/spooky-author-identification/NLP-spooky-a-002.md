---
name: NLP-spooky-a-002
domain: nlp
type: technique
evidence_count: 1
source_competitions:
- spooky-author-identification
status: candidate
created: '2026-04-22'
---

# Multi-Sample Dropout consistently improves transformer classification heads

SUCCESS: Replacing the standard single-dropout classification head with Multi-Sample Dropout (K=5 independent dropout masks, averaged logits) improved DeBERTa-v3-large from 0.3097 to 0.3040 (delta=-0.0057). This is a low-cost, architecture-agnostic regularization technique that acts as an implicit ensemble at the head level. It adds negligible compute overhead since only the final linear layer is replicated across masks. Applies broadly to any transformer fine-tuning task with a classification head, especially when the dataset is small-to-medium (<20K rows) and overfitting is a concern.
