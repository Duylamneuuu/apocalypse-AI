# AI handoff — read before making changes

> **New mandatory entrypoint:** `docs/MASTER_PLAN.md` + `docs/EXECUTION_BOARD.md` define the CURRENT plan and task queue. This file and the historical `docs/ROADMAP.md` are secondary; some old states were superseded by EXP-004. Every agent should take an active ID from the execution board rather than inventing another experiment.

**Latest product clarification (2026-11-21):** Read `docs/WORK_HANDOFF.md` and `docs/DUAL_TRACK_ARCHITECTURE.md` first. **The independent 0.6B model is the main output**, with an eventual open-source/Hugging Face model release. The Android app runs it and optionally retrieves reputable offline references. Owner wants model improvement, not a document-only app. Commit meaningful changes and update `docs/WORK_HANDOFF.md` every session so ChatGPT Work can take over.

The owner wants **agent-operated workflows through connected plugins**, with minimal manual SSH/Console work. This is a hobby/research proof of concept, **not a survival roleplay game**.

## Goal

An offline Android question-answering assistant for hypothetical survival/loss-of-connectivity scenarios. Research small ~300–600M LM, offline Vietnamese/English interface or translation, local knowledge retrieval and measured device performance.

## Updated cost/consent boundary (2026-11-21)

The owner has **explicitly delegated autonomy for bounded GPU experiments** and asked to begin caution when estimated promotional credits are down to $50. This supersedes the former per-run approval gate, but does **not** eliminate potential real-money charges on AWS Paid Plan. Use the concrete control policy in `docs/OPERATIONS.md`: check credits and billing before creating compute; one GPU at a time; runtime ceilings; no persistent endpoint; pause if credit <=$50, uncovered cost or anomalies. Avoid burning credits without measured progress.

GitHub docs can be edited as requested. Read-only AWS inspection is generally appropriate. S3 storage can have small recurring fees; do not call it categorically free.

## What actually happened

- EC2 NVIDIA GPU smoke test PASS, instance terminated and volume deleted. **21 Nov update:** `BoxUsage:g4dn.xlarge` Usage `$0.011835` and Credit `-$0.011835` confirmed; gp3 EBS storage was also credit-offset (estimated bill).
- SageMaker `lastsignal-lora-pilot-20261120-a` Completed on `ml.g4dn.xlarge`; 320 billable seconds.
- SageMaker charge `$0.0655060461` showed matching `-$0.0655060461` Credit in Cost Explorer (**estimated** bill).
- Private S3 bucket holds training code, dataset and `model.tar.gz` adapter. Training result quality remains unverified.
- AWS Core can read Billing, SageMaker, S3, IAM and execute scoped API workflows through connector. GitHub connector can write repository files.
- No currently running GPU at last inspection in `us-east-1`.

## Next agent checklist

1. Read `README.md`, `docs/STATE.md`, `docs/EXPERIMENTS.md` and `docs/ROADMAP.md`.
2. Verify current AWS state rather than trusting docs are live.
3. Read existing `pilot_eval.json` and benchmark outputs, using existing artifact; do not launch GPU for this.
4. EC2 and SageMaker billed Usage/Credit pairs are now confirmed in 20 Nov daily Cost Explorer data (checked 21 Nov); only recheck if reconciliations change.
5. The real training script and original datasets are versioned in `experiments/exp001/train.py` and `data/prototype-v1/`. **Review their unverified contents** before reuse; never commit AWS secrets.
6. Curate sourced evaluation and training materials and clearly flag synthetic draft claims.
7. If launching a delegated bounded experiment: follow `docs/OPERATIONS.md`, set a time cap, capture logs and metrics, terminate cleanly, verify credit offset later and report costs.

## Avoid mistakes

- Quota approval is separate from credit eligibility.
- Credit service eligibility does not categorically prove a particular GPU SKU is covered; observed SageMaker Usage + matching Credit is stronger account-level evidence.
- EC2 startup and shutdown timestamps are not an exact billed-duration report; observed compute charge is `$0.011835`.
- Job `Completed` means infrastructure/training process succeeded, **not** that model answers improved or are safe.
- No emergency-grade reliability claims or guaranteed survival outcomes.
