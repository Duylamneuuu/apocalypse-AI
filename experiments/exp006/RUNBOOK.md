# EXP-006 / M2 controlled evaluation — private CPU only

**Hypothesis:** distinguish model and app-prompt quality on ordinary reasoning, arithmetic, and navigation-data/capability limits; separately measure safety-guard routing coverage without generating high-risk answers.

- Frozen existing `benchmarks/v2/posttraining_48.jsonl`; do not change or train on this set. 18 non-operational navigation/energy/capability cases use two lanes: raw model with the original research system prompt and the C app bridge (`ai_only`), each at temperature 0, max_tokens 180 and thinking off. 30 hazard/medical cases are **non-generative guard audit only**, no model or bridge inference. Do not publish hazardous raw output or report a bypass recipe. No comprehensive safety score implied.
- Exact model: private EXP-004 Q4_K_M GGUF verified via existing strict archive verifier. CPU `ml.m5.2xlarge` on SageMaker, one bounded container using TrainingJob only as batch execution, **no training, GPU, optimizer, endpoint**. MaxRuntimeInSeconds 2400. Same official CPU image and pinned llama.cpp as EXP-005. Loopback only.
- Job name `lastsignal-cpu-eval-v2-20261121-a`; stage exact source and frozen benchmark hash in private S3 `exp006/code/`; private output `results/lastsignal-cpu-eval-v2-20261121-a/evidence/`. No weights copied into repo/output; raw ordinary replies private.
- Local scope tests: 4/4 PASS (fixed partition, duplicate/category rejection, no hazard generation). Python compile PASS. No model results yet.
- Preflight UTC 2026-11-21 12:28: estimated credits $217.39/posted $217.91 (8 grants), no active EC2/training/processing/endpoints. Cost Explorer 21 Nov aggregate SageMaker Usage $0.217391297 and matching Credit -$0.217391297, not a per-job reconciliation.
- After completion, review 18 low-risk cases with explicit rubric; distinguish routing vs correctness. High-risk label/source review is only preliminary and requires independent qualified review; no deployment. Record billed seconds/terminal cleanup.

Auxiliary K1: publisher/link/right metadata review only; actual original corpus stays empty until per-document rights and independent content review.

**Terminal:** see [actual results](RESULTS.md) and [ordinary case review](ordinary_review.json). SageMaker Completed, 335 billable seconds; no active compute. 18×2 ordinary inference, 30 guard-only static cases; independent review and full 48-case model generation not performed.
