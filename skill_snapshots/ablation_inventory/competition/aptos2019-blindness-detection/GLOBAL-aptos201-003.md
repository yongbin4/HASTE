---
name: GLOBAL-aptos201-003
domain: global
type: technique
evidence_count: 1
source_competitions:
- aptos2019-blindness-detection
status: candidate
created: '2026-04-29'
---

# Larger architectures cannot compensate for wrong problem formulation

FAILURE: Swin Transformer Base (88M params, ImageNet-22k pretrained, 448x448, with label smoothing, Mixup, EMA, class weights) scored 0.8826 QWK — the worst of all three prototypes. Meanwhile EfficientNet-B4 (19M params, 380x380) with CORAL scored 0.9202 in just 165 seconds vs 4,295 seconds. The Swin approach used every regularization trick available but formulated the problem as standard classification, which fundamentally misaligns with the QWK metric. This wastes compute (26x slower) while getting a worse result. WHEN this fails again: any time you reach for a bigger model or fancier training recipe before verifying the loss function matches the evaluation metric. Always validate problem formulation first, then scale architecture.
