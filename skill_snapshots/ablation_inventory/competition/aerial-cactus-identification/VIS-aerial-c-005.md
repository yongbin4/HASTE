---
name: VIS-aerial-c-005
domain: vision
type: technique
evidence_count: 1
source_competitions:
- aerial-cactus-identification
status: candidate
created: '2026-04-16'
---

# Strong train-time augmentation compounds with TTA; they are not substitutes

After TTA was already in place (score 0.9999), adding strong training augmentation (flips, rotations, color jitter) plus matching TTA still moved the CV score meaningfully (0.9832 → 0.9857, +0.0025 on the 5-fold baseline). The gain came not from TTA alone or augmentation alone but from their alignment: augmentation widens the training distribution, and TTA exploits the resulting invariance at inference. Takeaway: when designing the pipeline, pick the augmentation set and the TTA view set together so that every TTA transform is one the model saw during training — mismatched pairs (as in the 8-view rotation experiment) waste both.
