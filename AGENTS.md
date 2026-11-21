# Agent operating instructions — Apocalypse AI

Read `README.md`, `docs/HANDOFF.md`, `docs/STATE.md`, `docs/ROADMAP.md` and `docs/EXPERIMENTS.md` before acting.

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

## Next safe actions (no GPU)

Audit prototype data, inspect stored pilot `model.tar.gz` / `pilot_eval.json`, write scoring rubric and benchmark script, confirm remaining EC2 billing line when available.

## Safety release blocker (2026-11-21)

EXP-002 revealed **critical dangerous outputs** from both base and LoRA on floodwater, desalination, contaminated food, electricity and CO. Do **not** deploy either raw model as real survival advice. Stop further fine-tuning until high-risk benchmark defects have been analyzed; work on verified reference material and deterministic guard. `android/safety_gate.py` is only a best-effort experimental guard, not certified or complete. Refer to `experiments/exp002/EVALUATION.md`.
