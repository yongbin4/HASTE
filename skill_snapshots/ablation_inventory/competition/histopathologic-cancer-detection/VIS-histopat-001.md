---
name: VIS-histopat-001
domain: vision
type: technique
evidence_count: 1
source_competitions:
- histopathologic-cancer-detection
status: candidate
created: '2026-04-27'
---

# Vision Transformers (Swin-V2) outperform CNNs for fine-grained medical imaging

SUCCESS: Swin-V2 Base (phase0_2, 0.9970) beat ConvNeXt-Large (phase0_1, 0.9963) and EfficientNet-B4 (phase0_0, 0.9923) on histopathologic cancer detection. The window-based self-attention in Swin captures local spatial relationships critical for distinguishing cancerous tissue patterns. This advantage is most pronounced in tasks requiring fine-grained texture/pattern discrimination at the patch level. For standard object-classification tasks where global shape matters more than local texture, the gap narrows and the extra compute may not be worthwhile.
