---
name: GLOBAL-mlsp-201-001
domain: global
type: technique
evidence_count: 1
source_competitions:
- mlsp-2013-birds
status: candidate
created: '2026-04-29'
---

# For audio competitions with pre-extracted tabular features, go back to raw audio with pretrained audio transformers

SUCCESS: The dataset was presented as 258 rows x 291 tabular features (pre-extracted spectral features), but the raw audio spectrograms were available. Replacing the tabular LightGBM pipeline (AUC 0.8214) with end-to-end AST (Audio Spectrogram Transformer) fine-tuning yielded AUC 0.9281 (+0.1067). Even using frozen AST embeddings as features for LightGBM gave +0.0418. The pretrained audio representations from AudioSet capture far richer structure than hand-crafted spectral features. Applies whenever a competition provides pre-extracted features but raw signals (audio, images, time-series) are also accessible — always check if a pretrained foundation model on the raw modality can leapfrog the tabular approach.
