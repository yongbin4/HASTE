---
name: GLOBAL-siim-isi-002
domain: global
type: technique
evidence_count: 1
source_competitions:
- siim-isic-melanoma-classification
status: candidate
created: '2026-04-30'
---

# EVA02-Large ViT is too slow for time-constrained single-GPU competitions despite promising trajectory

EVA02-Large (eva02_large_patch14_448, pretrained IN-22K→IN-1K) with layer-wise LR decay (decay_rate=0.65) and BF16 showed a promising learning curve: val AUC 0.8958→0.9207→0.9220 over just 3 epochs. But each epoch took ~73 minutes with batch_size=16 + grad_accum=2, meaning 10 planned epochs would take 12+ hours. The training was terminated at the hard timeout, wasting all compute since only 3 of 10 epochs completed. FAILURE: The model was too large for the available time budget. In time-constrained settings, always estimate total training time (steps × time_per_step × epochs) before committing to a large model. Prefer models that can complete full training in <50% of the time budget to leave room for inference and unexpected delays. Supported by prototype 1 (0.7917 final due to incomplete training).
