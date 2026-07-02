---
name: TAB-nomad201-001
domain: tabular
type: technique
evidence_count: 1
source_competitions:
- nomad2018-predict-transparent-conductors
status: candidate
created: '2026-04-29'
---

# Partial Radial Distribution Functions (PRDF) are the highest-impact feature for crystal property prediction

SUCCESS: Adding per-element-pair PRDF features (binned pairwise distance histograms from xyz atomic coordinates) produced the largest single improvement in the entire run, reducing RMSLE from 0.0603 to 0.0539 (delta=-0.0064, a 10.6% relative improvement). This dwarfed all subsequent modeling improvements combined. For materials science / crystal structure tasks where xyz coordinate files are available, computing pairwise radial distribution functions between element types should be the first feature engineering step. The key insight is that these features capture local chemical environment information that simple aggregate statistics (cell volume, density) miss entirely.
