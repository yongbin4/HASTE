---
name: VIS-histopat-004
domain: vision
type: technique
evidence_count: 1
source_competitions:
- histopathologic-cancer-detection
status: candidate
created: '2026-04-27'
---

# Layer-wise LR decay + Mixup provides a reliable boost for pretrained CNN fine-tuning

SUCCESS: ConvNeXt-Large with layer-wise LR decay (factor=0.9) and Mixup (alpha=0.2) scored 0.9963 (phase0_1), a +0.0040 gain over EfficientNet-B4 without these techniques (phase0_0, 0.9923). While some of this gap is model capacity, the same techniques were absent from refinement runs that used ConvNeXt variants and those scored lower. Layer-wise decay prevents catastrophic forgetting in early layers while allowing task-specific adaptation in later layers. Mixup regularizes against overfitting on small-to-medium datasets. These two techniques should be default additions when fine-tuning ImageNet-pretrained models, especially on medical imaging where datasets are moderately sized.
