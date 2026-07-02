---
name: VIS-dogs-vs--002
domain: vision
type: technique
evidence_count: 1
source_competitions:
- dogs-vs-cats-redux-kernels-edition
status: candidate
created: '2026-04-27'
---

# CLIP-pretrained ViT underperforms ImageNet-22k CNNs on binary image classification

FAILURE: ViT-Large CLIP (0.0550) scored 4.5x worse than ConvNeXt-Large ImageNet-22k (0.0122) on dogs-vs-cats. CLIP pretraining optimizes for vision-language alignment, producing features tuned for broad semantic similarity rather than fine-grained visual discrimination. Combined with label smoothing (pushing targets to 0.05/0.95), the model's predictions were poorly calibrated for a log-loss metric. For binary or few-class image classification, prefer ImageNet-22k supervised pretraining (ConvNeXt, EfficientNetV2) over CLIP. Reserve CLIP backbones for zero-shot, retrieval, or tasks requiring semantic features. (Evidence: phase0_1 at 0.0550 vs phase0_0 at 0.0122.)
