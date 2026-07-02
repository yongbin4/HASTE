---
name: TAB-random-a-005
domain: tabular
type: technique
evidence_count: 1
source_competitions:
- random-acts-of-pizza
status: candidate
created: '2026-04-17'
---

# PCA on high-dimensional embeddings provides minimal gains and risks losing signal

Applying PCA to reduce 768-dim sentence-transformer embeddings yielded only +0.0010 improvement (0.6880→0.6889). Meanwhile, aggressive SVD reduction on TF-IDF features (50→15 components) actively hurt (-0.0077). Dimensionality reduction on already-learned representations rarely helps tree-based models, which handle high-dimensional sparse inputs reasonably well. The compute spent on tuning PCA components is better spent on other approaches. This applies particularly to small datasets (~4000 rows) where the curse of dimensionality is less severe for ensemble methods.
