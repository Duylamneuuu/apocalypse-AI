# EXP-010 — model prompt screen completed, translation blocked

**SageMaker Failed; harness PARTIAL.** Model results recovered, no valid translation results in this job. No new training/Android/release.

- Job `lastsignal-cpu-dual-language-20261121-a`, one CPU ml.m5.2xlarge, 2026-11-21 16:20:55 → 16:26:40 UTC, 345 billable seconds. Code `d6e06561f09e3ed0a6ece325bbe297a849b092c2`. Both exact Qwen V2 and LFM 350M artifacts independently verified, same prior pinned llama.cpp. No hazard generation or deployment. Frozen ordinary and translation input hashes unchanged.
- 72/72 model replies received (18 per variant and track), zero transport error. **No prompt change accepted**; required strict formatting and correct reasoning not achieved.

| Track / variant | Strict correct /18 | Invalid format /18 | Leading-choice diagnostic correct /18 |
| --- | ---: | ---: | ---: |
| Qwen VI control | 0 | 17 | 6 |
| Qwen VI careful | 1 | 15 | 7 |
| LFM EN control | 3 | 10 | 6 |
| LFM EN careful | 2 | 13 | 7 |

Strict score is preregistered one-letter response; additional post-hoc leading-choice diagnostic recognizes initial A/B/C before punctuation/text, **not** content correctness. In some responses the chosen letter contradicts the later content, so don't use that diagnostic as full accuracy. Both models still make simple arithmetic and instruction-following mistakes. More detailed prompting alone not justified for main app. [Diagnostic by category](model_diagnostic.json). No change to existing model/guard; not a blind general test.

## Translator result

- Argos v1.9 official download failed HTTP 403; do not bypass. No translations generated.
- Official VietAI EnViT5 revision `840bc88104d5a4277af740eaedb024df8c3093e7` downloaded (input 1,100,503,117 bytes SHA256 `eef48b3eee23aae577e965ce8da5b2e9dcadfc4d08a85e2a302ef4b929fb613e`), but CT2 4.8.0 and Transformers 4.55.4 incompatible (T5 init received unexpected dtype). No translations generated.
- Corrective hypothesis: run **translation-only**, CT2 4.8.3 and Transformers 4.57.3 (documented dtype support), EnViT5 and official Helsinki OPUS-MT en-vi/vi-en as distinct accessible alternative; no retry of denied Argos route. Same immutable 16 bilingual pairs, 32 directions per translator. No repeated LLM inference.

S3 readback private summary SHA256 `2d2cf9e4c1b58d8408cee3fed45cd1595f41ca804693cd37e40d3c9ad95b1bf7`, ordinary response evidence SHA256 `e7895dc608d131eb48c19d5919f28ccbb5b14bff7e8888475b48f3a0bfa4cfb2`. Postflight zero active training/processing/endpoints/EC2 (us-east-1), 8 grants $217.91 posted/$217.39 estimated. Estimated aggregate usage credit matched preflight, individual offset pending. 5 source tests and CI PASS, additional 2 review tests PASS. [EXP-011](../exp011/RUNBOOK.md) translation-only recovery prepared.

## Translation recovery

[EXP-011 actual results](../exp011/RESULTS.md): EXP-011 completed, 139 CPU billed seconds, 64 valid translations: EnViT5 12/16 VI→EN + 15/16 EN→VI PASS, OPUS 5/16 + 6/16; both failed zero-material-change gate. Actual EnViT5/LFM 511.4 MB vs Qwen 396.7 MB; OPUS/LFM 384.1 MB but serious meaning errors. No translator promotion. Zero active compute, $217.39 estimated / $217.91 posted; individual offset pending.
