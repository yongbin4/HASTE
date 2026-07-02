---
name: NLP-jigsaw-t-001
domain: nlp
type: technique
evidence_count: 1
source_competitions:
- jigsaw-toxic-comment-classification-challenge
status: candidate
created: '2026-04-27'
---

# DeBERTa-v3-base is a strong default for multi-label text classification

Fine-tuning DeBERTa-v3-base on the toxic comment dataset achieved 0.9925 mean column-wise ROC AUC, a +0.0119 improvement over the NB-SVM baseline (0.9806). The first attempt with DeBERTa failed entirely — likely due to attempting the -large variant which exceeded available resources or had training instability. The successful run explicitly used the base variant (184M params). Lesson: when fine-tuning transformers in a constrained environment, start with -base models and only scale up if resources and time allow. DeBERTa-v3-base hits a strong accuracy-cost tradeoff for NLP classification tasks.
