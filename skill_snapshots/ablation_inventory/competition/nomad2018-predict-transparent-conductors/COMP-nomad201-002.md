---
name: COMP-nomad201-002
domain: tabular
type: technique
evidence_count: 1
source_competitions:
- nomad2018-predict-transparent-conductors
status: candidate
created: '2026-04-16'
---

# Advanced periodic crystal descriptors (SOAP, Ewald, PRDF) fail or hurt on small crystal datasets

FAILURE: Multiple attempts at sophisticated periodic-structure descriptors backfired. PRDF features caused a catastrophic +0.0230 regression in the first attempt (0.0585→0.0815). SOAP descriptors and Ewald sum matrix eigenvalues both crashed/failed entirely. SchNet GNN also didn't improve (+0.0001). Meanwhile, simpler structural features extracted directly from geometry.xyz coordinates gave steady gains (-0.0013, -0.0042). WHY: With only 2400 samples, high-dimensional periodic descriptors massively overfit or introduce numerical instability. WHEN this fails again: any materials-science competition with <5K samples and crystal structure data. Prefer simple geometric statistics (bond lengths, coordination numbers, cell volumes) over library-computed descriptors like SOAP/PRDF/Ewald.
