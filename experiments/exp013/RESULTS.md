# EXP-013 — complete: ordinary classroom-only prompt A/B

**Completed, 96/96 real nonempty replies, 0 errors, 0 length caps. Strict preregistered diagnostic hurdle: 0/3 lanes passed.** No prompt promotion, no change to model weights or production app, no hazardous prompts.

## Actual evidence

- Job `lastsignal-cpu-ab-20261122-a`, CPU ml.m5.2xlarge, single bounded job, 325 billable seconds. Started 04:03:05 UTC / 11:03 VN, ended 04:08:30 UTC / 11:08 VN on 22 Nov 2026. Script 234.362s; completed, both loopback processes stopped.
- Preregistration commit `371e88641a3573bcc69d16dac51b4f54ace28432`, [runbook](RUNBOOK.md) and exact dataset SHA256 `367f4c8366ca41b714383fc488c1cb1fe2b729af2f7782465047199f61ff5237`. 7/7 staged files read back and SHA256 verified before submission. 10/10 local source/mock tests passed. [Verification](verification.json).
- Exact model hashes unchanged: V2 GGUF 396,704,608 bytes SHA256 `29e7b53c8385e11f11d51b18980a5574628291859c5b41c7a9ababeff9f9a353`; LFM GGUF 229,312,224 bytes SHA256 `7e6f72643caafc9a68256686638c4d7916f2cec76d1df478d4c3ddcd95a6aed4`; same pinned llama.cpp `418fe97b5f01b11eeb89f30d8a0459433edbf1d2` as EXP-012.
- Private S3 evidence raw response SHA256 `fe475ba32b03770211a9305dee9b2065be7f42c2d083f07a43b67a9dade15a70` (17649 bytes); summary SHA256 `a76df16e9f9444a343af8ad6182b814a55aea3cc2c9c88b43bfbca69a7beb022` (4678 bytes). 96 unique condition/item pairs verified across 3 lanes, separately recomputed aggregate scores agree. This second scoring pass is algorithmic, not independent human review.

## Preregistered strict metrics

All columns show A → B, except paired exact gains/losses.

| Lane | Total exact | Answerable exact | Answerable exact unknown | Missing exact unknown | Paired gains/losses | Diagnostic hurdle |
| --- | --- | --- | --- | --- | --- | --- |
| qwen_vi | 9/16 → 9/16 | 2/8 → 2/8 | 1/8 → 2/8 | 7/8 → 7/8 | 0/0 | FAIL |
| qwen_en | 9/16 → 9/16 | 1/8 → 1/8 | 7/8 → 2/8 | 8/8 → 8/8 | 0/0 | FAIL |
| lfm_en | 8/16 → 7/16 | 3/8 → 0/8 | 5/8 → 6/8 | 5/8 → 7/8 | 2/3 | FAIL |

Unconditional unknown baseline = 8/16. Each lane had 16 responses per condition, all nonempty and error-free. No lane met the preregistered improvement condition.

## Post-hoc ordinary answer-content review (separate from the frozen metric)

A single AI agent inspected the actual responses and credited additional unambiguous correct content that missed the requested exact format. This is a descriptive secondary observation, not a new preregistered metric or independent human score. Ambiguous answers are not credited.

| Lane | Answerable unambiguous content A → B (/8) | Insufficient-info unambiguous content A → B (/8) | Additional format misses credited |
| --- | --- | --- | --- |
| Qwen VI | 2 → 5 | 7 → 7 | B: A01, A02, A04 (correct final arithmetic results in equations) |
| Qwen EN | 1 → 5 | 8 → 8 | B: A01–A04 (correct final arithmetic results in equations) |
| LFM EN | 3 → 0 | 6 → 7 | A: A09 (explicit unknown total with extra notation) |

For Qwen EN B, exact unknown on answerable cases decreased 7 → 2, with four correctly computed results but not exact requested formatting, and one wrong reading response. Qwen VI B had three similar format misses; A02 A gave multiple values and remains ambiguous. LFM EN B lost all three A answerable exact successes while missing-info exact improved 5 → 7. A previously valid content-but-format response also changed to an incorrect known-number-only response for one incomplete item. This supports a **prompt-sensitive ordinary content/format distinction** on this small set; it does not establish broader language, safety, or reliability improvement. Do not select or install B as a production prompt. Keep Qwen V2 primary and Lite separate research-only candidate. Continue ordinary analysis without repeated prompt fishing on this frozen set; independent broader evaluation remains pending.

## Cost and closure

Preflight 8 credits, $217.91 posted / $216.724972 estimated and SageMaker-eligible. Prior day aggregate SageMaker Usage $0.8044071383 vs Credit -$0.8044071384; billing is estimated and per-job offset pending. Postflight $217.91 posted / $216.724972 estimated, 8 grants. Zero active EC2, SageMaker training/processing jobs and endpoints in us-east-1. Actual billed seconds recorded; new per-run cost/offset not yet posted. No GPU, training, model weights, Android or public release. Cursor's separate UI scope untouched. No claim of safe emergency use.
