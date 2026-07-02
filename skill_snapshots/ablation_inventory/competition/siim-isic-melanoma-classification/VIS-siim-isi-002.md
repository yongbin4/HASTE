---
name: VIS-siim-isi-002
domain: vision
type: technique
evidence_count: 1
source_competitions:
- siim-isic-melanoma-classification
status: candidate
created: '2026-04-30'
---

# Avoid EVA-02 Large for time-constrained competition environments

FAILURE: EVA-02 Large was the initial backbone choice but caused timeout failures — it never produced a valid submission. The model's inference and training cost exceeded the available compute budget in the MLE-Bench environment. WHY it failed: EVA-02 Large (304M params) has high memory and compute requirements that don't fit within typical competition time limits, especially with large image datasets. WHEN it might fail again: any competition with wall-clock constraints and image datasets >10K samples. Prefer EfficientNetV2 family which offers better compute-to-accuracy tradeoff in constrained settings.
