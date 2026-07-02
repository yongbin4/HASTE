---
name: VIS-aerial-c-002
domain: vision
type: technique
evidence_count: 1
source_competitions:
- aerial-cactus-identification
status: candidate
created: '2026-04-28'
---

# Upscaling tiny images beyond 2x can hurt performance

FAILURE: Resizing 32x32 source images to IMG_SIZE=64 (2x upscale) with EfficientNet-B0 5-fold CV scored 0.9945, which was worse than the same model at native 32x32 resolution (1.0000). The 64px run was the only experiment that scored below perfect. Upscaling introduces interpolation artifacts and forces the network to process padded/blurred information that wasn't in the original data. For tiny source images (≤32x32), prefer keeping the input size at or near native resolution rather than aggressively upscaling. If upscaling is needed for architecture compatibility, use minimal upscaling (e.g., 32→48 rather than 32→128). The ConvNeXt-Tiny at IMG_SIZE=128 still scored 1.0000, but that likely reflects the model's robustness rather than upscaling being beneficial — and it cost significantly more compute.
