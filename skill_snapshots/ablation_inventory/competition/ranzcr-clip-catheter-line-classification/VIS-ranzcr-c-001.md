---
name: VIS-ranzcr-c-001
domain: vision
type: technique
evidence_count: 1
source_competitions:
- ranzcr-clip-catheter-line-classification
status: candidate
created: '2026-04-30'
---

# EfficientNet-B5 Noisy Student pretraining is highly effective for medical image classification

Using tf_efficientnet_b5_ns (Noisy Student pretrained) with a 512x512 input size achieved a strong score (0.9254) on multi-label chest X-ray catheter/line classification. The Noisy Student pretraining, which uses semi-supervised learning on ImageNet, transfers remarkably well to medical imaging despite the large domain gap. Key setup: linear head (2048→11), BCEWithLogitsLoss, differential learning rates (backbone 1e-5, head 1e-4), cosine annealing with 1-epoch warmup, and AdamW with weight_decay=1e-4. Supported by phase0_0 results.
