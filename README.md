# Apocalypse AI / LastSignal

**Status:** Experimental research — not a certified emergency or survival system.

A small **offline Android AI assistant** for practical hypothetical survival and lost-connectivity questions. This is **not a game, roleplay character, or cloud chatbot**. The aim is to evaluate whether a lightweight language model (about 300–600M parameters), optional offline VI↔EN translation, and locally stored reference materials can produce useful answers without Internet access.

> **Operating rule:** Do **not** start, restart or provision paid GPU compute (EC2 or SageMaker), endpoints, or other costly cloud resources without explicit per-run approval from the owner. The first SageMaker pilot was started earlier than intended; do not repeat that mistake.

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

**Current priority:** source-review and freeze the 100-question benchmark, then prove offline Android inference before approving another GPU experiment. Existing pilot output reviewed 21 Nov: adapter is valid, three saved answers show partial improvements but quality remains inconclusive. EC2 and SageMaker GPU promotional credit offsets were both confirmed in estimated daily Billing data.

## Safety and reproducibility

- Prototype training examples are **synthetic and unreviewed**; not validated survival instructions.
- Verify practical claims using cited and reputable reference materials. Treat medically/physically hazardous incorrect advice as a hard failure.
- Record dataset licenses/checksums, model revisions, results, cost and cleanup evidence for each experiment.
- Never commit API keys, credentials, presigned URLs, private customer data or generated model weights.

This repository is the planning, source and AI handoff home; AWS S3 stores training artifacts.
## Safety release blocker

The 2026-11-21 100-case evaluation identified **dangerous responses** from both base and LoRA models regarding floodwater, seawater filtration and other hazards. The raw model **must not be used for real survival decisions**. A deterministic high-risk guard exists only as an unverified prototype. See [EXP-002 evaluation](experiments/exp002/EVALUATION.md). Further training is paused while critical failures are addressed.
