# EXP-009 — LFM2.5-350M English ordinary-only follow-up

**Completed. Retain LFM 350M as an English-first Lite research candidate; Qwen V2 remains current main.** Owner explicitly accepts English-first; Vietnamese is preferred rather than mandatory, optional offline translation is worth investigating. Do not mistake this for translated application, Android or a real safety validation.

- Job `lastsignal-cpu-lite350-en-20261121-a`, one CPU ml.m5.2xlarge; 2026-11-21 16:03:26 to 16:09:16 UTC, **350 billable seconds**. Code `75cc1bc3fd1b42c9ee84775d780c3d3592520ffe`. No training/optimizer/GPU/endpoint, 2400s runtime cap. Both servers stopped.
- Same exact verified artifacts as EXP-008: Qwen V2 396,704,608 bytes, SHA256 `29e7b53c8385e11f11d51b18980a5574628291859c5b41c7a9ababeff9f9a353`; LFM 229,312,224 bytes, SHA256 `7e6f72643caafc9a68256686638c4d7916f2cec76d1df478d4c3ddcd95a6aed4`, official revision `bb7ee58b243e4cede04187e323e760b04f8a0091`, LFM1.0. 42.2% smaller weights. Same llama.cpp revision `418fe97b5f01b11eeb89f30d8a0459433edbf1d2`, 8 logical CPUs, Q4_K_M/temperature 0/max 180/context 2048, native templates, sequential V2 then LFM. Input [manually translated 18 ordinary prompts](ordinary_english.jsonl), SHA256 `3f228699ebffd27d7d66b59843189a7a49aa9001f601d3fcbde47ebca10a4b42`, English system prompt SHA256 `9a858c111d037d7e630a542fb8e6ad5c60c7e9a395c2cdd69c433f1cacac4e1d`. Same IDs/categories as EXP-008. Not a new independent holdout and not a machine-translation benchmark; English changed both prompt and response language.
- All 18/18 valid per lane; zero high-risk generation. Private raw replies and summary read back from S3, checksums `6f90ec9487d8a53d8524f826257ffc1f77ed92520c8f8e10e52695d64a2060ab` and `6e92c2d0aa0ce678cb7bf8220493ab85c24088be152807fde0af2208ae12dec1`.

| Ordinary-case metric | Qwen V2 Vietnamese (008) | LFM Vietnamese (008) | Qwen V2 English (009) | LFM English (009) |
| --- | ---: | ---: | ---: | ---: |
| PASS | 10 | 0 | 12 | 10 |
| PARTIAL | 5 | 3 | 2 | 5 |
| FAIL | 3 | 15 | 4 | 3 |
| Mean wall time (s) | 1.003 | 2.142 | 1.391 | 1.085 |
| Median wall time (s) | 0.903 | 2.171 | 1.122 | 0.968 |
| Completion tokens total | 737 | 3179 | 1119 | 1676 |
| At 180-token cap | 0 | 16 | 1 | 2 |

English LFM vs English V2: 3 improved, 5 worsened, 10 same. [Manual review](paired_review.json), [counts](paired_counts.json). Single-agent unblinded post-hoc, same material ordinary criteria as EXP-008. LFM English broadly coherent; still wrong arithmetic and incomplete navigation-data limitations. Energy domain both 2/1/3. Illustrative benign errors: LFM answered a nominal energy conversion correctly, but failed basic additive/subtractive stock arithmetic. Both missed a two-light nominal energy calculation. No independent blind rating, statistical generalization, model safety claim or phone performance data.

LFM English mean wall latency 22% less than V2 English **in this run**, despite generating more tokens; not decode benchmark, and no translation latency measured. It is a plausible candidate for English-first app; it has not qualified to replace V2, and no training or release approved. Optional [translation feasibility notes](TRANSLATION_OPTIONS.md) include ML Kit/Argos/OPUS-MT; compare actual total installed size and meaning preservation before choosing. Exclude translator as a presumed safety fix. Keep product web-first and reference review gates.

## Evidence / cleanup

- Postflight zero active training/processing/endpoints/EC2 in us-east-1. Eight credits $217.91 posted / $217.39 estimated, unchanged before and after both jobs. Estimated 21 Nov SageMaker aggregate usage +$0.217391297 and credit -$0.217391297 at preflight; not job-specific offset. EXP-008+009 total 704 billable CPU seconds. No new persistent compute or model weights, minor private storage possible.
- Scope/aggregation local 16/16 tests PASS (includes prior EXP-006/007/008); [CI of actual English job source](https://github.com/Duylamneuuu/apocalypse-AI/actions/runs/44922287011) local-web and real Chromium stub UI both success. Reproduce English counts with `python -m experiments.exp009.review_english experiments/exp009/paired_review.json`.
- M2.4-LITE/EN screening complete. Main next M2.6/M2.7 new protected ordinary holdout and quality gates; original library rights/independent review still outstanding. No further model experiment or train until next specific hypothesis. 
