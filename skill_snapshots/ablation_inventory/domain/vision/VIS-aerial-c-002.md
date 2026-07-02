---
name: VIS-aerial-c-002
domain: vision
type: technique
evidence_count: 1
source_competitions:
- aerial-cactus-identification
status: domain
created: '2026-04-16'
---

# VIS-aerial-c-002

Ensemble diversity pays when new members come from architecturally distinct families, but saturates once the inductive-bias space is covered. Adding another CNN family (e.g., ResNet, EfficientNet, ConvNeXt) to a CNN ensemble tends to keep contributing; adding a transformer-based vision model on top of a near-saturated CNN ensemble often fails to add signal. Prioritize diversity across inductive biases, and stop adding members once gains flatten.
