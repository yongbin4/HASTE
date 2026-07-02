---
name: GLOBAL-text-nor-002
domain: global
type: technique
evidence_count: 1
source_competitions:
- text-normalization-challenge-english-language
status: candidate
created: '2026-04-30'
---

# Class-conditioning fragments lookup tables and hurts coverage

FAILURE: Switching from a global (before → after) lookup to a class-conditioned ((class, before) → after) lookup dropped accuracy from 0.9939 to 0.9902 (delta=-0.0037). Even using ground-truth class labels only recovered to 0.9922. The class dimension fragments the lookup table, reducing hit rates for rare tokens — a token seen 5 times globally may appear only once per class, making the class-conditioned lookup miss. Adding a global fallback AFTER class-specific lookup yielded +0.0000, confirming the global lookup already covers everything the class-specific one does. Watch for this whenever adding a conditioning variable to a lookup/memorization approach: if coverage drops more than precision gains, the extra dimension hurts.
