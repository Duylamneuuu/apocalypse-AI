# Agent operating instructions — Apocalypse AI

> **LATEST OWNER PIVOT (2026-11-21):** **Web-first and source-library-first.** Read `docs/WEB_FIRST_PLAN.md` and `docs/EXECUTION_BOARD.md`; build a usable local desktop-browser AI web app with full verifiable offline reference passages **before** Android device work. Android M4/M5 **HOLD** until W1.7 & K1.6/K1.7. Keep Qwen3-0.6B model as conversational star; no cloud endpoint assumed; source rights/accuracy required.

> **MANDATORY CURRENT ENTRYPOINT (2026-11-21):** Read `docs/MASTER_PLAN.md` (contract and acceptance gates) then `docs/EXECUTION_BOARD.md` (single current queue) **BEFORE** historic roadmaps or experiments. Pick only 1 active task + 1 independent auxiliary task, use stable task ID in commits and update both board and `docs/WORK_HANDOFF.md` with actual evidence after every meaningful session. Historical instructions below remain only if they do not conflict with these documents. **Do not launch more GPU jobs just to use credits.**

Read `README.md`, `docs/MASTER_PLAN.md`, `docs/WEB_FIRST_PLAN.md`, `docs/EXECUTION_BOARD.md`, `docs/HANDOFF.md`, `docs/STATE.md` and latest experiment report before acting.

## Global audience clarification — 2026-11-22

**Owner clarification (2026-11-22): global product, Vietnamese-led.** LastSignal is intended for people worldwide; Vietnamese is a priority language, not an audience restriction. Keep Qwen V2 primary and the English-first Lite candidate pending evidence. Language and publisher jurisdiction are separate; do not imply any source applies worldwide or to a user's location without independent contextual review. Default to an all-regions catalog, no geolocation or inferred jurisdiction. Review applicable local context, not just Vietnam. This does not change web/library-first priority or independent review, training, device and release gates.

## Latest product architecture — 2026-11-21

**Model-first two-track project.** The user prioritizes improving a **Qwen3-0.6B** Vietnamese-oriented independent offline model with eventual open-source release; the Android app is the second deliverable, using the model as the main engine **plus optional offline documents/retrieval**. This is a fun experimental project, not primarily a document search app, and not a certified emergency tool. Read `docs/DUAL_TRACK_ARCHITECTURE.md`, `model/README.md`, and `docs/WORK_HANDOFF.md`. Do not switch to larger models by default or create a separate GitHub repo without a reason.

**Mandatory handoff practice:** After each meaningful session, commit findings/code/decisions to GitHub and update `docs/WORK_HANDOFF.md` so ChatGPT Work or another agent can continue without hidden chat context. Respect other agents' branches and existing work.

## User intent

The owner wants to delegate implementation, AWS administration and debugging to connected tools as much as possible. This is a hobby experiment: a compact offline **Android survival-scenario question-answering assistant**, not a game or roleplay bot.

## Delegated AWS compute authorization — updated 2026-11-21

**The owner has explicitly delegated autonomy for bounded experiments while AWS estimated promotional credit remains above $50**, superseding the earlier per-run approval rule. This does not guarantee that credits offset every charge. Read `docs/OPERATIONS.md` before new resource creation. Check current credits, current services and EC2/SageMaker billing; allow only one GPU job at a time; cap each initial new GPU job to at most 3600 training seconds and roughly $2 compute until more empirical evidence is collected. Avoid persistent endpoints/notebooks and clean up every run. Immediately pause *new* jobs and alert the owner if estimated remaining credits <=$50, if a GPU charge appears without credit offset after billing updates, or if unusual cost/resource behavior is detected. Do not auto-spend the $167 headroom as a target.

Read-only AWS checks, source edits and analysis may proceed when relevant and authorized. Distinguish ongoing minor S3 storage charges from GPU usage. Do not configure GitHub Actions to automatically run cloud training.

## Existing resources

- AWS region: `us-east-1`.
- SageMaker training `lastsignal-lora-pilot-20261120-a` finished (320 billable seconds).
- Historical training code: `experiments/exp001/train.py` — exact S3 copy.
- Historical synthetic train/eval sets: `data/prototype-v1/` — **unreviewed for real-world advice**.
- S3 model artifact URI and credits: `docs/STATE.md`.
- Existing example evaluation artifacts have not yet been reviewed. Never assert model improvement without evaluation.

## Development workflow

1. Check source-of-truth files before modifying any AWS state.
2. Use a feature branch for experiments and explain changes in PRs.
3. Review safety-critical facts with trustworthy references and cite sources.
4. Keep holdout samples separate from training data and document scores.
5. Never commit tokens, account credentials, presigned URLs, real personal data, or generated weight blobs.
6. Log each experiment's runtime, billable seconds, credit offset, failure modes and cleanup proof.
7. Never describe this experimental model as certified emergency guidance.

## Archived next actions (superseded by EXECUTION_BOARD)

Inspect all EXP-002 outputs and classify systematic 0.6B errors; source-review benchmark facts; create an independent model release/verification path. Continue Android offline proof of concept and optional RAG modes in parallel. The EXP-001 artifact and EC2 billing were already inspected/verified.

## Safety release blocker (2026-11-21)

EXP-002 revealed **critical dangerous outputs** from both base and LoRA on floodwater, desalination, contaminated food, electricity and CO. Do **not** deploy either raw model as real survival advice. Do not **publicly release the current raw model as trusted survival advice**. Experimental fine-tuning can resume after high-risk failure patterns are documented, training and holdout sets are separated, and a controlled test is designed; there is no guarantee of error-free outputs. Work on verified reference material and the deterministic guard in parallel. `android/safety_gate.py` is only a best-effort experimental guard, not certified or complete. Refer to `experiments/exp002/EVALUATION.md`.
