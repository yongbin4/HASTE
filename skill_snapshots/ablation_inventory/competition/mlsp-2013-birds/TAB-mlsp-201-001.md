---
name: TAB-mlsp-201-001
domain: tabular
type: technique
evidence_count: 1
source_competitions:
- mlsp-2013-birds
status: candidate
created: '2026-04-24'
---

# Fine-tuned Audio Spectrogram Transformer (AST) dramatically outperforms frozen audio embeddings and hand-crafted features for bird audio classification

SUCCEEDED. On the MLSP 2013 birds dataset (22500 rows, 66 audio features), frozen pretrained audio embeddings (PANNS CNN14) provided negligible lift (+0.0017 AUC), while fine-tuning an AST end-to-end yielded a massive +0.1208 AUC jump (0.6982 → 0.8190). The key difference is that frozen embeddings were trained on AudioSet general audio events and don't adapt to the specific spectral signatures of bird species, whereas fine-tuning lets the model learn task-specific audio representations. This applies whenever the target audio domain is specialized enough that generic audio embeddings don't capture the discriminative features.
