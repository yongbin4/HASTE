---
name: GLOBAL-aptos201-004
domain: global
type: technique
evidence_count: 1
source_competitions:
- aptos2019-blindness-detection
status: candidate
created: '2026-04-27'
---

# Larger/newer architectures don't compensate for wrong problem formulation

FAILURE: Swin Transformer Base (phase0_1, 88M params, 448x448, ImageNet-22k pretrained) scored 0.8826 — the worst of all experiments — despite being a more powerful architecture than EfficientNet-B4 (phase0_0, ~19M params, 380x380) which scored 0.9202. The Swin experiment used cross-entropy classification while EfficientNet used CORAL ordinal regression. This demonstrates that problem formulation (how you frame the loss/targets) dominates architecture choice for ordinal prediction tasks. Additionally, the Swin experiment took 26x longer (4295s vs 164s). When compute is limited, invest in getting the formulation right on a smaller model before scaling up the backbone.
