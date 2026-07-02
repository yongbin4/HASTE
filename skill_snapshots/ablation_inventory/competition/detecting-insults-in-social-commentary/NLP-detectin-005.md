---
name: NLP-detectin-005
domain: nlp
type: technique
evidence_count: 1
source_competitions:
- detecting-insults-in-social-commentary
status: candidate
created: '2026-04-16'
---

# Preprocessing gains are small but additive when the input distribution is genuinely adversarial

A de-obfuscation preprocessing pass (normalizing leetspeak/adversarial profanity before tokenization) gave +0.0031 on toxic-bert and was kept. This is domain-specific: insult/toxicity datasets contain deliberate character-level obfuscation that tokenizers split into junk subwords, so normalizing recovers signal the model already knows from pretraining. On clean text (news, reviews) this would likely be noise. Apply when: user-generated content, moderation-evasion behavior, or visible leetspeak/homoglyphs in the raw data. Skip when: curated/edited text.
