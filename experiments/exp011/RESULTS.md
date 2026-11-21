# EXP-011 — offline translation screen (ordinary text only)

**SageMaker Completed / harness DONE. Both candidates ran, but neither passes the preregistered translation gate.** No weights promoted or application changes. One single-agent unblinded bilingual review; not an independent or broad validation.

- Job `lastsignal-cpu-translation-20261121-b`, one `ml.m5.2xlarge`, 1800s limit, 2026-11-21 16:32:44–16:35:03 UTC, **139 billable seconds**; script runtime 47.036s. No GPU, new training, LLM inference, endpoint or Android. Exact job-source commit `f3d35e7deae9fce3ded81f2b0d6eac01783c27bb`.
- Recovered from EXP-010: CTranslate2 4.8.3 + Transformers 4.57.3 actually worked. EnViT5 source pinned/hash verified; OPUS-MT independent pair pinned/hash recorded; INT8 CPU conversion succeeded. No Argos retries.
- Inputs: the same 16 ordinary bilingual statements, two directions per candidate, SHA256 `ce287c99f5a856f155509ca6f1e2250a4c83ab93744d33d5393ab6435e84b505`.
- Private S3 evidence retained under `results/lastsignal-cpu-translation-20261121-b/evidence/`, read back after terminal status. Raw summary SHA256 `4f1f6b1c93ba65cb1472f47640e915e7ca8242aa17e350bdfe84abd16b359884`, raw translation response SHA256 `e80bf2db07054316af343a74d9a6afbc11028dcac3763888a0c8bde73e7098cd`. All 64/64 nonempty, no transport errors. [Per-row output and manual review](review.json), review SHA256 `9a1ade7c6a0e267a4a4a33bcede8ca168d4215fa0d6f22d204418f5436a1dc6e`. 7/7 local scope and aggregation tests PASS.
- [Pinned EXP-011 runbook](RUNBOOK.md), [EXP-010 results](../exp010/RESULTS.md). 

## Meaning preservation

| Candidate | Direction | PASS /16 | PARTIAL | FAIL | Material changes | Gate |
|---|---|---:|---:|---:|---:|---|
| VietAI EnViT5 INT8 | VI→EN | 12 | 3 | 1 | 1 | FAIL |
| VietAI EnViT5 INT8 | EN→VI | 15 | 0 | 1 | 1 | FAIL |
| Helsinki OPUS-MT INT8 | VI→EN | 5 | 5 | 6 | 6 | FAIL |
| Helsinki OPUS-MT INT8 | EN→VI | 6 | 1 | 9 | 9 | FAIL |

Gate: ≥15/16 full preservation and zero FAIL, ERROR or material meaning changes in **each** direction. Outputs reviewed for meaning, not mere similarity to reference. Nonmaterial omissions and ambiguity PARTIAL; materially changed quantity, currency, actor, condition, location or timing FAIL. Examples: EnViT5 T-016 VI→EN switches sender's current location to past; EN→VI T-015 uses teacher-specific "Thầy" instead of neutral first person. OPUS T-002 maps 27.5 kg to 225 kg (VI→EN) or 22 kg (EN→VI), T-013 replaces Minh and An with Jimmy/Alex (VI→EN). EnViT5 27/32 PASS vs OPUS 11/32. No claims beyond this small development set; no operational/emergency text tested.

## Measured size and speed

Decimal MB; CT2 converted model files + separately counted tokenizer files (may conservatively overlap with conversion output); no runtime/app/document corpus/cache overhead. EnViT5 OpenRAIL, OPUS-MT official checkpoints Apache-2.0. Converted artifacts not retained, measurement only; no redistribution rights review.

| Configuration | Translator bytes | LLM + translator bytes | Mean translator latency (CPU, both dirs) |
|---|---:|---:|---:|
| Qwen V2 Q4_K_M alone | 0 | 396,704,608 | n/a |
| LFM2.5-350M Q4_K_M alone (English) | 0 | 229,312,224 | n/a |
| LFM + EnViT5 INT8 | 282,041,853 | 511,354,077 | 0.098s |
| LFM + OPUS-MT INT8 pair | 154,785,509 | 384,097,733 | 0.058s |

EnViT5 model.bin SHA256 `aa117dc06b26f018f1ae8a89f99af4f369c0a26a6bac543f575bce0c62bd2f08`; source `eef48b3eee23aae577e965ce8da5b2e9dcadfc4d08a85e2a302ef4b929fb613e`.
OPUS EN→VI model.bin SHA256 `1d18bc1c4fa11ac7535cf62e9e4cf2fc437666368e9c2e15263fee0dea101b26`; source `50eec80a5807001b9efdf06e76a2d3a7ed61d798af6bc96539ea7679f7d97a99`.
OPUS VI→EN model.bin SHA256 `5e2c12db02a70df47266bda2bec237a05cbbadc02e636d59603647d05b5ec379`; source `b824e712e1668a5387d897cdd55f58ef45431bd61b14298d0426650cda4de58d`.
Source revisions and licenses in [runbook](RUNBOOK.md). CPU translator time does not equal mobile latency; no integrated roundtrip measured.

**Decision:** Keep Qwen Vietnamese as primary. LFM remains a separate lightweight English research candidate. EnViT5 is the stronger translation candidate in this sample but adds ~282 MB, so with LFM it is ~28.9% larger than Qwen alone. OPUS pair is ~3.2% smaller in combination but fails the meaning screen badly. Do not integrate either translator now. No promoted model prompt from EXP-010. Focus next M2.6/M2.7 ordinary independent holdout and measured gates; ordinary deterministic calculation/format evaluation is a prospective dev task. Independent rights/content review remains prerequisite for actual vetted document library; Android/public/GPU/V3 held.

## Cost and closure

Postflight GetCredits 8 grants, posted $217.91, estimated $217.39, zero active SageMaker training/processing/endpoints and EC2 in us-east-1. Preflight same credit, all active compute zero; eligible SageMaker credit $217.39. Daily 21 Nov at preflight estimated SageMaker Usage +$0.217391297 / Credit -$0.217391297 (aggregate before this job); Cost Explorer and S3 small charges also offset at that observation. Individual job offset not established; do not claim exact per-job cost or zero future card charges. EXP-010 + EXP-011 total 484 billed CPU seconds. No permanent compute; private evidence and retained S3 objects may incur storage costs.
