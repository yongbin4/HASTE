---
name: NLP-jigsaw-t-002
domain: nlp
type: technique
evidence_count: 1
source_competitions:
- jigsaw-toxic-comment-classification-challenge
status: candidate
created: '2026-04-27'
---

# NB-SVM is a reliable non-neural baseline for text classification

Replacing LightGBM with NB-SVM (Naive Bayes log-count ratios as features for a linear model) scored 0.9806 on multi-label toxic comment classification. While it didn't improve over the initial baseline, it established a solid non-neural reference point. NB-SVM is fast to train, interpretable, and competitive on bag-of-words text tasks — making it the right first model to get a working submission before investing in transformer fine-tuning. Applies to any text classification task where you want a quick, robust baseline.
