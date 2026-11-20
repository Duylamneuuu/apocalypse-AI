# Agent operating instructions — Apocalypse AI

Read `README.md`, `docs/HANDOFF.md`, `docs/STATE.md`, `docs/ROADMAP.md` and `docs/EXPERIMENTS.md` before acting.

## User intent

The owner wants to delegate implementation, AWS administration and debugging to connected tools as much as possible. This is a hobby experiment: a compact offline **Android survival-scenario question-answering assistant**, not a game or roleplay bot.

## Stop condition: do not start paid AWS resources

**Do not start any paid GPU, SageMaker training job, model endpoint, notebook, EC2 instance, scheduled paid service or new paid workload without explicit user approval for that particular run.** A previous training job was run prematurely. Billing credits do not make spending risk zero.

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
