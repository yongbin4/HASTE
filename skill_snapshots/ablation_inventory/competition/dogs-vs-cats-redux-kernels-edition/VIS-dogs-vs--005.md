---
name: VIS-dogs-vs--005
domain: vision
type: technique
evidence_count: 1
source_competitions:
- dogs-vs-cats-redux-kernels-edition
status: candidate
created: '2026-04-27'
---

# Progressive resizing (curriculum learning) adds complexity without accuracy gain on well-pretrained models

FAILURE: EfficientNetV2-L with 3-phase progressive resizing (224→384→480) plus SWA scored 0.0145, worse than fixed 384x384 ConvNeXt (0.0122), at 2x the runtime (3,910s vs 1,834s). When the backbone is already pretrained at high resolution on ImageNet-22k, progressive resizing doesn't provide the curriculum benefit it offers when training from scratch. The final 480x480 phase may also overfit to training-set-specific high-frequency details. For pretrained models, pick a single resolution near the model's pretrained resolution and stick with it. (Evidence: phase0_2 at 0.0145 vs phase0_0 at 0.0122.)
