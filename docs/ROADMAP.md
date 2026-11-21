# Roadmap / Experiment gates

## Phase 0 — Validate before scaling GPU

- [x] EC2 `g4dn.xlarge` smoke test; device NVIDIA detected; terminated.
- [x] SageMaker pilot Qwen3-0.6B LoRA `lastsignal-lora-pilot-20261120-a` completed.
- [x] Verify SageMaker compute cost offset by promotional credit in Cost Explorer.
- [x] Verify EC2 compute + EBS gp3 fees were offset by Credit in Cost Explorer (confirmed 21 Nov 2026; estimated bill).
- [x] Inspect existing `model.tar.gz` and `pilot_eval.json` (11 files, LoRA adapter confirmed; three baseline/after generations reviewed). Results: pipeline PASS; model quality INCONCLUSIVE. See `experiments/exp001/EVALUATION.md`.
- [x] Version the exact training script and dataset snapshot from S3 in this repository (`experiments/exp001/`, `data/prototype-v1/`).
- [ ] Audit synthetic examples for factual accuracy with authoritative references.
- [x] Specify 100-question benchmark categories and grading rubric in `docs/BENCHMARK_PLAN.md`.
- [x] Author 100 distinct draft benchmark questions with no exact overlap with 55 training questions (`benchmarks/v1/holdout_100.jsonl`).
- [ ] Source-review safety-critical expected facts, freeze dataset revision and score all 100 cases (draft is **not yet certified**).
- [ ] Compare baseline and trained outputs without contaminating evaluation.

**Updated delegation 2026-11-21:** Owner permits autonomous **bounded** GPU experiments while promotional credits remain >$50. Follow `docs/OPERATIONS.md`: check balance/offsets, one GPU job at a time, finite runtime, stop on un-offset costs or anomalies. No always-on paid endpoints.

## Phase 1 — Controlled research with delegated bounded compute

- [ ] Run EXP-002 Qwen3-0.6B base vs LoRA 100-case comparison and manually grade; job `lastsignal-benchmark100-20261121-a` submitted (2026-11-21). Separate English testing remains TBD.
- [ ] Evaluate multilingual direct answers vs optional offline VI–EN translation.
- [ ] Try Qwen or another smaller 300–360M model, if licensing and runtime permit.
- [ ] Curate training examples with evidence and source attribution.
- [ ] Run bounded LoRA job, record exact model revision, training args, steps, billable seconds, cost and credit offset.
- [ ] Analyze failure cases and return on additional GPU spending.

## Phase 2 — Offline Android prototype

- [x] Draft Android localhost chat UI, Python local-RAG bridge and Termux/llama.cpp proof-of-concept instructions (`android/web/index.html`, `android/bridge.py`, `android/README.md`), not yet device-tested.
- [x] Draft 25 source-linked knowledge cards and stdlib BM25 retriever (`knowledge/v1/`).

- [ ] Merge or adapt LoRA weights; choose GGUF/MNN or runtime supported by target model.
- [ ] Build bare-minimum Android UI (no remote inference dependency).
- [ ] Load local references and cite sources; avoid unaudited high-risk step-by-step guidance.
- [ ] Test on real Android device: RAM, speed, storage, battery, thermal behavior, offline mode.
- [ ] Benchmark Vietnamese negation and uncertainty under adversarial inputs.

## Phase 3 — Validation and iteration

- [ ] Strengthen a curated, verified offline knowledge pack.
- [ ] Expand evaluation to unknown scenarios, ambiguous prompts, harmful assumptions and source conflicts.
- [ ] Document limitations prominently; this remains a hobby/research experiment.

## Workflow

- `main`: source of truth for stable docs and validated scripts.
- `exp/<experiment>`: isolated training/evaluation changes.
- Each run gets an EXP record, cost cap, terminal-state verification and a clear user approval.
- No credentials, presigned URLs or full model weight blobs in Git.
