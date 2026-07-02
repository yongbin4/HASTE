---
name: VIS-dogs-vs--003
domain: vision
type: technique
evidence_count: 1
source_competitions:
- dogs-vs-cats-redux-kernels-edition
status: candidate
created: '2026-04-27'
---

# Mixup+CutMix without label smoothing is a strong default for transfer learning on image classification

SUCCESS: ConvNeXt-Large with Mixup (α=0.2) and CutMix (α=1.0) applied randomly, combined with standard BCE loss (no label smoothing), achieved 0.0122 log loss. In contrast, adding explicit label smoothing (0.05/0.95 targets) on the ViT experiment produced 0.0550. Mixup/CutMix already act as implicit label smoothers by interpolating training pairs — stacking explicit label smoothing on top pushes predictions away from confident outputs, which directly penalizes log loss. For log-loss-scored competitions, use Mixup+CutMix but keep hard labels. (Evidence: phase0_0 at 0.0122 with Mixup+CutMix vs phase0_1 at 0.0550 with label smoothing.)
