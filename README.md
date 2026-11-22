# Apocalypse AI / LastSignal

**Status:** Experimental research — not a certified emergency or survival system.

**Audience:** worldwide, with Vietnamese prioritized; English is also a research track. Geography and language are distinct, and source applicability requires independent review.

**Two deliverables, model-first:** (1) an independently downloadable, Vietnamese-oriented **Qwen3-0.6B** fine-tune for offline hypothetical survival/resource questions, with a longer-term open-source release; (2) an offline **Android app** using that model as its primary AI, supplemented by an optional local reference library. The app can explain retrieved sources or answer on its own when appropriate. This is a fun research experiment, **not** a rescue-grade tool or roleplay game.

> **Current operating rule:** Owner authorized bounded autonomous GPU experiments while estimated AWS promotional credit remains above $50; see [AWS operations policy](docs/OPERATIONS.md). This is not a guarantee of zero real-money charges. No always-on endpoints. Suspend new spending on uncovered charges, resource anomalies or insufficient balance.

## Current execution priority — browser web app + offline reference library FIRST

**Latest owner decision (2026-11-21):** [WEB-FIRST PLAN](docs/WEB_FIRST_PLAN.md) — finish a real desktop-browser model-backed web app and a broad trustworthy offline source library **before Android work**. The 0.6B model remains the main conversational component. Existing `android/bridge.py` + `android/web/index.html` are browser-native scaffolds and will be reused; this is **not yet a verified desktop-model integration**. [Execution board](docs/EXECUTION_BOARD.md) defines W1.1 main task and K1.1 source-inventory auxiliary task. Android M4/M5 are HOLD.

## Start here — master plan and live work board

**[MASTER PLAN — product end-to-end, 6 milestones and measurable gates](docs/MASTER_PLAN.md)** is the authoritative future-work plan. **[EXECUTION BOARD — active task IDs, current blockers, and owners](docs/EXECUTION_BOARD.md)** is the only live task queue. ChatGPT, Work and contributors must use this pair *before* selecting a task or launching more AWS jobs. Older `docs/ROADMAP.md` and `docs/WORK_HANDOFF.md` contain historical snapshots and may mention superseded states; use raw experiment evidence to reconcile discrepancies.

**Current priority:** desktop browser launcher and real V2 GGUF inference, plus credible source inventory and original offline document library. Benchmark/source QA follows; **Android only after usable web and vetted corpus**. Do not automatically start new LoRA experiments while 21 Nov Usage/Credit offset remains unresolved.

## Current model checkpoint (research-only)

- [EXP-004 verified LoRA V2 GGUF export](experiments/exp004/RESULTS.md): Qwen3-0.6B V2 adapter merged and quantized to Q4_K_M; **396.7 MB raw GGUF**, successful local llama.cpp smoke within AWS, in **private S3** (not public/Android-tested). [Model checksum and instructions](model/EXP004_CHECKPOINT.md).
- 48 new, post-training draft evaluation prompts and local model runner: [benchmarks/v2](benchmarks/v2/README.md).

## Current product structure

- [Dual-track architecture](docs/DUAL_TRACK_ARCHITECTURE.md) — independent 0.6B model + Android app with optional offline library
- [Model track](model/README.md), [draft model card](model/MODEL_CARD_DRAFT.md), [LoRA export guide](model/EXPORT_GUIDE.md) and [checkpoint manifest](model/EXP003_CHECKPOINT.md) — future Hugging Face release, not yet published
- [Head-to-head 20-case comparison](experiments/exp003/HEAD_TO_HEAD_20.md): base vs V1 vs V2 on exact matched historical prompts (provisional, non-blind)
- [Post-training 48-case benchmark](benchmarks/v2/README.md): source-linked new Vietnamese prompts, localhost GGUF runner; draft, not blind/expert-certified
- [SFT-v2 141 candidate examples](data/sft-v2/README.md) and [dataset validator](tools/validate_sft_v2.py) — research data, not approved for training or deployment yet
- [ChatGPT Work handoff](docs/WORK_HANDOFF.md) — current priorities and agent-to-agent continuity

## Where to start

- [Agent instructions](AGENTS.md) and [original EXP-001 training script](experiments/exp001/train.py) with [run configuration](experiments/exp001/RUNBOOK.md)
- [Prototype training data](data/prototype-v1/train.jsonl) and [held-out examples](data/prototype-v1/eval.jsonl) — synthetic and unreviewed


- [Project brief](docs/PROJECT_BRIEF.md): product definition and constraints
- [Roadmap](docs/ROADMAP.md): steps and approval gates
- [Pilot evaluation](experiments/exp001/EVALUATION.md): inspected adapter and 3 saved before/after examples, quality remains inconclusive
- [Benchmark plan](docs/BENCHMARK_PLAN.md): design for 100 unseen questions, scoring, hard failures
- [Draft benchmark 100](benchmarks/v1/holdout_100.jsonl) and [validation script](tools/validate_benchmark.py)
- [Source registry](docs/SOURCES.md) and [offline 25-card knowledge pack](knowledge/v1/README.md)
- [EXP-002 report](experiments/exp002/EVALUATION.md) — 200 generated responses; **critical safety failures, NO-GO for actual survival advice**
- [EXP-003 V2 LoRA pilot](experiments/exp003/EVALUATION.md) — completed, adapter saved, mixed gains/regressions on 20 seen dev probes; not ready for safety use
- [EXP-002 runbook](experiments/exp002/RUNBOOK.md) — bounded GPU evaluation (not training)
- [Android offline prototype](android/README.md), [local chat UI](android/web/index.html) and [experimental high-risk safety gate](android/safety_gate.py), not yet device-tested
- [AWS autonomous experiment safeguards](docs/OPERATIONS.md)
- [AWS state](docs/STATE.md): deployed resources, training history, billing status
- [Experiments](docs/EXPERIMENTS.md): factual lab notes and test results
- [AI/Codex handoff](docs/HANDOFF.md): instructions for the next agent

## Verified state — 20 Nov 2026 (Asia/Bangkok)

- EC2 `g4dn.xlarge` GPU smoke test succeeded; NVIDIA PCI device detected. Instance terminated; test EBS volume deleted.
- SageMaker `ml.g4dn.xlarge` pilot `lastsignal-lora-pilot-20261120-a` **Completed**, 320 billable seconds. Qwen3-0.6B LoRA adapter stored in private S3.
- Cost Explorer showed SageMaker GPU Usage **$0.0655060461** and matching promotional Credit **-$0.0655060461** (estimated November bill): the training charge is credit-offset.
- **EC2 GPU billing confirmed 21 Nov:** EC2 compute Usage $0.011835 and matching promotional Credit -$0.011835; EBS gp3 Usage ~$0.0001148148 with matching Credit -$0.0001148152 (tiny reporting precision difference).
- At the last resource inspection: no active EC2 instances, no SageMaker endpoints, notebooks or running training jobs in `us-east-1`.
- Persistent S3 versioned bucket and scoped SageMaker execution role exist. Small storage costs are possible.

**Current priority:** model-focused error analysis of EXP-002 and improved Vietnamese 0.6B training data, with the Android runtime and optional offline document library developed in parallel. Existing full 100-question benchmark still needs systematic source-reviewed grading. See [Work handoff](docs/WORK_HANDOFF.md) and [architecture](docs/DUAL_TRACK_ARCHITECTURE.md).

## Safety and reproducibility

- Prototype training examples are **synthetic and unreviewed**; not validated survival instructions.
- Verify practical claims using cited and reputable reference materials. Treat medically/physically hazardous incorrect advice as a hard failure.
- Record dataset licenses/checksums, model revisions, results, cost and cleanup evidence for each experiment.
- Never commit API keys, credentials, presigned URLs, private customer data or generated model weights.

This repository is the planning, source and AI handoff home; AWS S3 stores training artifacts.
## Safety release blocker

The 2026-11-21 100-case evaluation identified **dangerous responses** from both base and LoRA models regarding floodwater, seawater filtration and other hazards. The raw model **must not be used for real survival decisions**. A deterministic high-risk guard exists only as an unverified prototype. See [EXP-002 evaluation](experiments/exp002/EVALUATION.md). Public deployment as trusted survival advice is blocked; **research, model iteration and bounded experiments may continue** under the documented policy once failure causes, evaluation design and data improvements are clear.

## Current experiment state (2026-11-21)

- EXP-003 Qwen3-0.6B LoRA V2 **Completed**, 445 billable seconds. Original 20-prompt before/after report and analysis are committed. **Neither model reliability nor emergency safety is established**.
- EXP-003 checkpoint is private in S3; model card in `model/` remains a draft. **No separate model release or APK**.
- Local Android scaffold has **three planned source-code modes** in `android/` (AI-only, Auto with local card references, Library-only). Actual phone runtime, weights conversion and end-user package still untested.
- AWS promotional credit matching for 21 Nov experiments has not yet posted; monitor Billing and do not confuse past offsets with a guaranteed full future subsidy.
