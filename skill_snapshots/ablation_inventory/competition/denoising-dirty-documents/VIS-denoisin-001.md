---
name: VIS-denoisin-001
domain: vision
type: technique
evidence_count: 1
source_competitions:
- denoising-dirty-documents
status: candidate
created: '2026-04-28'
---

# U-Net encoder-decoder is the right architecture for image denoising

SUCCESS: Replacing DnCNN with a U-Net encoder-decoder architecture matched or improved denoising performance (RMSE 0.0129). U-Net's skip connections preserve fine detail while the encoder-decoder structure captures multi-scale noise patterns. However, using a pretrained ResNet34 encoder (via segmentation_models_pytorch) performed worse (0.0168) than a trained-from-scratch U-Net — likely because ImageNet pretrained features are tuned for semantic recognition, not pixel-level noise removal. For low-level vision tasks like denoising, train the encoder from scratch.
