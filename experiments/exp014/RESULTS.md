# EXP-014 B — actual ordinary base versus V2 comparative result

**Completed. 128/128 real nonempty responses, 0 request errors, 1 base length cap, no V2 cap.** No inference in failed attempt A. Retrospective ordinary classroom comparison, not an independent holdout or quality/safety promotion gate.

## Provenance and validation

- Corrected source `71d4a43cff86101619371ab240d55ed8027abbf6`, [preregistered design](RUNBOOK.md), 8/8 staged exact files verified, 12/12 local tests PASS. Same unchanged frozen EXP-013 questions and A/B conditions; no changes to prompts or training.
- Attempt A failed due to mistyped expected tensor digest; [failure report](FAILURE_A.md). Actual source and GGUF matched EXP-007 in both attempts. Attempt B completed, both loopback processes stopped, timestamp 07:30:40–07:37:50 UTC, 22 Nov. 430 billed CPU seconds, 293.3 s script runtime. CPU ml.m5.2xlarge only.
- V2 exact private EXP-004 GGUF `29e7b53c8385e11f11d51b18980a5574628291859c5b41c7a9ababeff9f9a353` (396,704,608 bytes), reconstructed official base GGUF `69c2290171811af2256b9280187092a862af6b4b12afb53b09fb405531d6267e` (484,219,840 bytes), same verified base source as EXP-007 and pinned llama.cpp `418fe97b5f01b11eeb89f30d8a0459433edbf1d2`. Different conversion paths/representation and fixed checkpoint order confound causal training and latency interpretations.
- Raw response SHA256 `2b77081f5e8f59ee3cd59f21b12d2b07ea23d3101057d490f9b47b472fa5d7e8` (24350 bytes), summary SHA256 `8f26f540fa592e8af6772e58c6b25705726de7f84a7ecb5dd82f94c4b3f28d80` (5443 bytes); private originals read back. Independently recomputed exact and paired aggregate counts agree in all four conditions, 16 unique IDs per condition per checkpoint. [Verification](verification_b.json).
- **All 64/64 V2 reply strings identical** to previously recorded EXP-013 Qwen outputs (32 VI, 32 EN), matched by ID/condition; old evidence hash `fe475ba32b03770211a9305dee9b2065be7f42c2d083f07a43b67a9dade15a70`. This confirms replay for this frozen dev set, not a new sample or general determinism guarantee.

## Frozen strict scoring

| Language / condition | Base exact | V2 exact | Answerable exact base → V2 | Missing-info exact unknown base → V2 | Paired gains/losses |
| --- | --- | --- | --- | --- | --- |
| vi/A | 9/16 | 9/16 | 2/8 → 2/8 | 7/8 → 7/8 | 0/0 |
| vi/B | 9/16 | 9/16 | 1/8 → 2/8 | 8/8 → 7/8 | 1/1 |
| en/A | 8/16 | 9/16 | 0/8 → 1/8 | 8/8 → 8/8 | 1/0 |
| en/B | 8/16 | 9/16 | 0/8 → 1/8 | 8/8 → 8/8 | 1/0 |

Total exact: base 34/64 vs V2 36/64. Don't treat repeated variants or languages as independent observations, or treat strict format misses as definitely content errors. No independent statistical or human quality conclusion. V2 tied in Vietnamese and gained one exact response in each EN condition. Both checkpoints remain weak on this narrow answerable classroom test; the result gives no evidence of a large V2 degradation on these particular items, but cannot isolate training effects or exclude regression elsewhere. Preserve V2 as research primary, base as comparison, LFM research-only. Do not promote prompt B or use these frozen items for training.

## Closure

A 431 + B 430 = **861 billed CPU seconds total**, including the wasted A attempt. Pre-/postflight eight grants, $217.91 posted / $216.724972 estimated. Aggregate 21 Nov SageMaker usage and credit matched as preflight documented; current-day specific cost/credit posting pending. Postflight zero active EC2, SageMaker training/processing and endpoints in us-east-1. No GPU, new weights, Android, real emergency guidance, or public release. Cursor UI work untouched. Independent review and actual corpus gates still open; do not repeatedly probe this same dev set for a winner.
