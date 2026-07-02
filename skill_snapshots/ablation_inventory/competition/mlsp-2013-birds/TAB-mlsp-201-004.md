---
name: TAB-mlsp-201-004
domain: tabular
type: technique
evidence_count: 1
source_competitions:
- mlsp-2013-birds
status: candidate
created: '2026-04-29'
---

# Full-recording multi-crop inference beats fixed-length truncation for variable-length audio

SUCCESS: Replacing fixed 10-second audio truncation with full-recording multi-crop processing (splitting long recordings into overlapping crops and aggregating predictions) improved AUC from 0.9161 to 0.9198 (+0.0038). Bird vocalizations can occur at any point in a recording, so truncation risks discarding the most informative segments. The improvement is modest but consistent and essentially free at inference time. Applies to any audio classification task where target events are sparse and non-uniformly distributed across the recording.
