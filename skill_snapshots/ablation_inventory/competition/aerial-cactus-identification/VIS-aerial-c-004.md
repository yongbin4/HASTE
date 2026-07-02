---
name: VIS-aerial-c-004
domain: vision
type: technique
evidence_count: 1
source_competitions:
- aerial-cactus-identification
status: candidate
created: '2026-04-28'
---

# ConvNeXt-Tiny recovers from upscaling artifacts better than EfficientNet-B0

ConvNeXt-Tiny at IMG_SIZE=128 (4x upscale from 32x32 source) scored 1.0000, while EfficientNet-B0 at IMG_SIZE=64 (2x upscale) scored only 0.9945. This suggests ConvNeXt's architecture (larger kernel sizes, modern training recipe) is more robust to interpolation artifacts from aggressive upscaling than EfficientNet-B0. When you must upscale small images for compatibility with a pretrained backbone, ConvNeXt-family models may be a safer choice than EfficientNet. However, on this saturated task both matched at native resolution, so the advantage only manifests when upscaling is forced.
