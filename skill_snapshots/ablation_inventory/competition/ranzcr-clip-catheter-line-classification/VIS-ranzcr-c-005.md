---
name: VIS-ranzcr-c-005
domain: vision
type: technique
evidence_count: 1
source_competitions:
- ranzcr-clip-catheter-line-classification
status: candidate
created: '2026-04-30'
---

# BCEWithLogitsLoss with sigmoid is the correct formulation for multi-label medical image classification

This competition has 11 non-mutually-exclusive labels (catheter types/positions). Using BCEWithLogitsLoss with per-label sigmoid activation — NOT softmax/CrossEntropyLoss — is essential because multiple catheters can be present simultaneously. The prototype that used this correctly (EfficientNet-B5 with BCEWithLogitsLoss) scored 0.9254. Many medical imaging tasks are inherently multi-label (multiple findings per image), and mistakenly using softmax forces a single-label assumption that caps performance. Always check label statistics: if >1 positive label per sample on average, use BCE+sigmoid. Evidence: phase0_0 multi-label setup.
