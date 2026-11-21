# Roadmap / Experiment gates

> **LATEST OWNER ORDER (2026-11-21):** Browser web app + broad verified offline reference pack BEFORE Android. See `docs/WEB_FIRST_PLAN.md` and `docs/EXECUTION_BOARD.md`. This older roadmap is historical and may contain outdated priority statements.

> **HISTORICAL ROADMAP — not the live task queue.** As of 2026-11-21 use [MASTER_PLAN.md](MASTER_PLAN.md) for the current product contract and milestone gates, and [EXECUTION_BOARD.md](EXECUTION_BOARD.md) for live priorities/owners. Older checklist lines below may reflect superseded intermediate states or incomplete EXP-003 rating summaries; do not launch a job based on these alone.

## 2026-11-21 — revised priorities: model-first, two deliverables

**A. Independent 0.6B model is the primary research output.** Continue experimental improvement (Vietnamese, planning, factual reliability) with source-backed data, unseen evaluation and bounded GPU runs. **B. Android app is parallel**: model-first chat with optional source-backed local reference lookup, not a document-only app. Keep one GitHub engineering repo for both; plan Hugging Face model repository only for release. See `docs/DUAL_TRACK_ARCHITECTURE.md` and `docs/WORK_HANDOFF.md`.

**Immediate next:** classify all 100 EXP-002 mistakes (35 high-risk cases only preliminarily checked), define focused Qwen3-0.6B training improvements, test with an independent holdout. Release blocker applies to portraying unsafe outputs as trustworthy emergency advice, **not a ban on responsible research**.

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

- [x] Run EXP-002: 100-case base vs LoRA comparison, 200/200 outputs, 873 SageMaker billable seconds. Preliminary safety review found **critical unsafe answers**; see `experiments/exp002/EVALUATION.md`.
- [x] Create **provisional** full 100-case text-based triage scores and 200 raw outputs; see `experiments/exp002/FULL_REVIEW.md` and `triage_100_provisional.json`.
- [ ] Independently source/domain-review all safety-critical ratings, produce true audited scores and correct benchmark labels; do not call provisional scores confirmed accuracy.
- [x] Document model-first EXP-003 training hypothesis in `model/TRAINING_V2_PLAN.md`.
- [x] Draft 141 new Vietnamese SFT-v2 candidate Q/A examples with topic-source links, arithmetic checks and no exact prompt overlap (not yet independently reviewed).
- [x] Add dataset validation script and run five sample unit tests successfully.
- [ ] Independently source-review high-risk candidates, improve response diversity, and freeze train/val splits by paraphrase group.
- [x] Author a new 48-case **post-training unseen** development set (8 × 6), with official topic-source links and local GGUF runner (`benchmarks/v2/`); no exact normalized duplicate prompts. **Not a preregistered blind or expert-reviewed final holdout.**
- [ ] Source-review the new benchmark labels and establish a separate preregistered blind final holdout for credible publication.
- [ ] Evaluate multilingual direct answers vs optional offline VI–EN translation.
- [ ] **Optional, later:** compare a smaller 300–360M model only if 0.6B proves too heavy on real Android. Qwen3-0.6B is the default.
- [ ] Curate training examples with evidence and source attribution.
- [x] Research-only EXP-003 Qwen3-0.6B LoRA V2 (116 train / 25 validation) **Completed** on one T4, 445 billable seconds; adapter and 20-case before/after archived.
- [ ] **Resolve historical inconsistent provisional grading**: this old 9/5/6 summary conflicts with [HEAD_TO_HEAD_20.md](../experiments/exp003/HEAD_TO_HEAD_20.md) reporting 10/1/9 under another review. Use task M2.2 before claiming any count as authoritative. High-risk examples remain wrong.
- [ ] Confirm EXP-002/EXP-003/**EXP-004** usage/credit offsets when Billing data appear. Do not assume these 21 Nov jobs were compensated yet.
- [x] Three-way historical comparison on same 20 prompts: base output identical 20/20 across EXP-002/EXP-003; ordinal V1 0.25 vs V2 0.75 vs base 0.50 (draft review, **not blind**). See `experiments/exp003/HEAD_TO_HEAD_20.md`.
- [ ] Analyze failure cases and return on additional GPU spending.

## Phase 2 — Offline Android prototype

- [x] Draft Android localhost chat UI, Python local-RAG bridge and Termux/llama.cpp proof-of-concept instructions (`android/web/index.html`, `android/bridge.py`, `android/README.md`), not yet device-tested.
- [x] Draft 25 source-linked knowledge cards and stdlib BM25 retriever (`knowledge/v1/`).

- [x] Write/test local LoRA integrity verifier + merge/GGUF Q4_K_M export script (`model/export_adapter.py`); 6/6 archive-handling fixture tests passed. **No full model export has been executed yet.**
- [x] Merge real EXP-003 LoRA weights and quantize GGUF Q4_K_M (EXP-004 `Completed`; 396.7 MB; `llama-cli` smoke PASS; 3/3 HF adapter/merged prompts match). See `experiments/exp004/RESULTS.md`.
- [ ] Independently unpack and verify GGUF/report, run 48-case new benchmark, then test real Android offline.
- [x] Implement **source-code prototype** for AI-only / auto AI+sources / library modes with mode-specific source and status display; mock HTTP tests added, still **not device-tested**.
- [x] Add source-only offline browse of all 25 locally stored knowledge cards, list/detail read-only API, client-side filter; no cloud/model calls in browse mode.
- [ ] Test local browse functionality and real Android offline operation; expand from 25 draft cards to licensed, reviewed document pack.
- [ ] Run those tests, test all modes on real Android offline, capture RAM/token speed/heat evidence and package a usable app.
- [ ] Load local references and cite sources; avoid unaudited high-risk step-by-step guidance.
- [ ] Test on real Android device: RAM, speed, storage, battery, thermal behavior, offline mode.
- [ ] Benchmark Vietnamese negation and uncertainty under adversarial inputs.

## Phase 3 — Validation and iteration

- [ ] Strengthen curated, **source-reviewed** offline reference pack and test high-risk external safety gate (new experimental `android/safety_gate.py`).
- [ ] Expand evaluation to unknown scenarios, ambiguous prompts, harmful assumptions and source conflicts.
- [ ] Document limitations prominently; this remains a hobby/research experiment.

## Workflow

- `main`: source of truth for stable docs and validated scripts.
- `exp/<experiment>`: isolated training/evaluation changes.
- Each run gets an EXP record, cost cap, terminal-state verification and a clear user approval.
- No credentials, presigned URLs or full model weight blobs in Git.

## Product safety gate — 2026-11-21

EXP-002 disclosed dangerous advice about drinking floodwater or seawater filtered through cloth, generator/garage CO and floodwater electricity. **Raw base or LoRA model is NO-GO for a survival-assistance release.** The Android bridge now bypasses LM answers for recognized high-risk prompts, but this rule-based guard is not certified or comprehensive. See [`../experiments/exp002/EVALUATION.md`](../experiments/exp002/EVALUATION.md). Do not market the model as dependable emergency advice. Controlled training can resume with a documented fix hypothesis, verified examples and unseen validation; keep practical safety warnings and guard development in parallel.
