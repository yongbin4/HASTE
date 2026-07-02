---
name: VIS-siim-isi-002
domain: vision
type: technique
evidence_count: 1
source_competitions:
- siim-isic-melanoma-classification
status: domain
created: '2026-04-30'
---

# VIS-siim-isi-002

# Very large vision transformer backbones can exceed compute budgets in time-constrained environments

FAILURE: Certain heavyweight ViT variants (e.g., EVA-02 Large) may consume so much GPU time during training and inference that they never produce a valid submission within the allotted time. WHEN choosing a backbone under compute constraints, verify wall-clock training and inference cost on a small subset before committing to a full run. Prefer architectures with known cost profiles (EfficientNet family, ConvNeXt, standard Swin) over frontier-scale models unless compute headroom is confirmed. Related: GLOBAL-plant-pa-002 covers ensemble-level budget overruns; this learning addresses single-backbone budget overruns.
