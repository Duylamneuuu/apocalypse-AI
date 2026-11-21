# EXP-005 / W1.2-CPU — private CPU web compatibility experiment

**Owner direction:** use cloud-only CPU rather than the owner's laptop or restricted Work environment. This is an inference-only test of the existing quantized EXP-004 model, not a new fine-tune. No public endpoint, no public S3 link, no Android work.

## Inputs and acceptance

- Model: exact private EXP-004 archive, expected 386,138,089 compressed bytes; GGUF SHA256 `29e7b53c8385e11f11d51b18980a5574628291859c5b41c7a9ababeff9f9a353`, 396,704,608 bytes, strict verifier from main.
- Source: main `3d93cc581f33adcbcaa3e61f2ba62b0bf48d30d9` ten exact Git blobs, validated by Git blob SHA and staged in private S3 under `exp005/code/`. No credentials or weight files in Git.
- Runtime: official AWS PyTorch CPU container, pinned llama.cpp revision `418fe97b5f01b11eeb89f30d8a0459433edbf1d2`, build CPU-only; Chromium via pinned Playwright.
- Goal: independently read/hash the actual archive in a **different AWS CPU job**, then run the real 10-prompt localhost API smoke and actual Chromium chat/history/export/modes/empty corpus check. Raw results and screenshot remain in the private S3 evidence prefix. Record aggregate timing and distinguish safety overrides from model replies.
- Do not call this a Work desktop, physical Android, or expert-reviewed accuracy test. Full offline corpus remains empty.

## Exact bounded job configuration

- Job name: `lastsignal-cpu-web-smoke-20261121-a`
- Region: us-east-1; one `ml.m5.2xlarge`, no GPUs; 30 GB volume; max runtime 2400 seconds. No endpoint or training/optimizer operations: SageMaker TrainingJob is just the bounded container execution mechanism (same pattern as EXP-002 batch eval).
- Image: `763104351884.dkr.ecr.us-east-1.amazonaws.com/pytorch-training:2.10.0-cpu-py313-ubuntu22.04-sagemaker-v2.8` (official AWS DLC CPU release).
- Entrypoint: `python /opt/ml/input/data/code/cpu_web_smoke.py`. [Runner](cpu_web_smoke.py) checks the source/weight identities, builds llama-server, starts both loopback servers only, cleans them up, uploads evidence.
- Existing scoped LastSignal SageMaker execution role, private S3 artifact and code channel; S3 Block Public Access confirmed all four flags true.
- Output: `results/lastsignal-cpu-web-smoke-20261121-a/evidence/` (private summary, raw smoke, logs, screenshot) and normal SageMaker output TAR under the same job prefix. No weights in outputs.

## Preflight and observed start

2026-11-21 UTC: 8 promo grants, posted $217.91, estimated $217.39; all estimated credits list SageMaker as applicable. No active training/processing jobs, EC2 instance or endpoint. Quota `L-AD0A282D` ml.m5.2xlarge training job usage: 20. Cost Explorer still showed 20 Nov offset and no 21 Nov rows; actual CPU credit offset pending. This is a bounded experiment, not a guarantee of zero out-of-pocket cost. Pricing rate for this exact training SKU was not verified in Price List; use actual billing and billable seconds after job.

`CreateTrainingJob` accepted; initial `DescribeTrainingJob`: InProgress / Starting. Do not mark real compatibility or safety PASS until actual evidence and terminal status.

## Completion gate

Record terminal job/billed seconds and absence of residual compute; compare exact archive verification, real inference and actual browser evidence. Update Execution Board/Handoff with limitations. CPU smoke is a technical compatibility step; no public release or safety certification.

## Attempt A (terminal) and retry B

Attempt A independently verified the archive and ran the real CPU model/bridge; see [observed results](RESULTS_A.md). Browser dependency install failed due the container's nonstandard /tmp permissions. The app's smoke incorrectly rejected three guard references, and one direct arithmetic request returned HTTP 400; the CO phrasing also missed the keyword rule. The retry explicitly disables Qwen thinking through the pinned server's documented chat-template option, separates guard source labels and classification, covers the observed CO phrasing, retains actual HTTP error detail privately, and normalizes /tmp to the standard sticky mode only in the disposable root container before signed apt install. No security certificate or package verification is disabled. 15 local Python tests plus DOM smoke passed; real retry pending.

Retry name: `lastsignal-cpu-web-smoke-20261121-b`, same one CPU instance, max 2400 seconds, input code staged separately under `exp005/retry-b/code/`. Preserve A evidence; never overwrite it.

## Attempt B complete and prompt-only attempt C

[B actual results](RESULTS_B.md): technical real CPU + Chromium PASS 10/10 HTTP, 6 model + 4 guards, 9 browser cases. Screenshot verified but revealed poor arithmetic/no-source behavior. Owner expects model-first experience, so C makes one bounded prompt-only change to AI-only and Auto-empty context; no training or new weights. C will use `lastsignal-cpu-web-smoke-20261121-c`, same CPU and 2400s limit; preserve A/B outputs. The C browser runner also records three safe arithmetic samples for direct comparison. 

## Final decision

[Final results](RESULTS.md): attempts B and C completed real CPU+Chromium technical acceptance. C prompt-only basic arithmetic/follow-up improved; unit math and GPS still wrong. All three runs terminal and no active compute. Exact total 1005 billed seconds. This concludes W1.2 CPU alternate; no automatic additional inference/training jobs. M2 evaluation and K1 source-library work are next.
