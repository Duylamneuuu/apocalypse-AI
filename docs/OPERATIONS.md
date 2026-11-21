# AWS experiment operating policy — user delegation 2026-11-21

**Research focus:** Qwen3-0.6B independent model first; Android with optional offline reference library in parallel. See `docs/DUAL_TRACK_ARCHITECTURE.md`. Do not spend credit without a measurable hypothesis or just because funding exists. Keep `docs/WORK_HANDOFF.md` updated.

## Current authorization

The owner authorizes the agent to operate the Apocalypse AI project, including bounded AWS GPU experiments, without seeking per-run permission **while estimated remaining promotional credits are above USD $50**, and asks to be notified about problems. Earlier per-job approval text was superseded on this date.

**This is NOT a guaranteed financial spending cap.** Promotional-credit applicability and AWS billing lag can result in card charges even when credits remain. AWS Budgets are alerts, not hard stops. Do not treat the threshold as a target to use up credit.

## Hard workflow safeguards

1. **Before each job:** verify estimated remaining credits via Billing GetCredits; if <=$50, do not create additional GPU jobs and notify owner. Also verify current running EC2/SageMaker resources and latest Cost Explorer Usage/Credit to detect un-offset charges.
2. Keep **one GPU job at a time**, in `us-east-1`, using previously verified credit-covered SageMaker GPU where possible.
3. Until we establish robust evaluation and reliable billing, cap **each new job** at 3600 training seconds (SageMaker `MaxRuntimeInSeconds`), target compute cost under ~$2 and fail fast if unneeded. Do not enable always-on endpoints, Studio spaces, notebooks or recurring paid jobs.
4. Tag every resource `Project=LastSignal`, include experiment name, exact S3 artifact path and stop condition; keep S3 permission scoped.
5. A successful training job is not a successful model. Log evaluations against frozen holdout. Avoid dangerous survival recommendations without verified sources.
6. After each job, verify it is `Completed`/`Failed`/`Stopped`, no active paid compute remains, record billable seconds and later Cost Explorer credit offset.
7. If estimated remaining credit <=$50, if any significant **un-offset** GPU charge appears after Billing update, or unexpected resource/running time persists, pause new experiments and notify owner. Do not continue to create billable workloads until resolved.
8. For existing infrastructure, prefer editing the GitHub repo rather than deploying unrelated services. Never commit credentials, signed URLs or model weights.

## Monitoring

A ChatGPT automation, `Giám sát credit AWS`, checks daily for low remaining credit or un-offset GPU charges and alerts when warranted. **Periodic monitoring is not a real-time spending brake.**

## What to report

Repo commits, hypothesis, model/runtime, dataset hash, outcome, billable seconds, estimate and observed Usage/Credit, resource cleanup proof, any blockers.

Last observed 2026-11-21: 8 grants, $217.91 posted remaining, $217.76 estimated remaining; EC2 and SageMaker usage of 2026-11-20 had matching credit offsets.

## Temporary product-quality hold (2026-11-21)

EXP-002 on the 100-case benchmark produced clearly dangerous water and electrical advice even after LoRA. **No unreviewed model release marketed as reliable survival advice.** After documenting failure classes, confirming source-backed data and designing independent evaluation, measured experimental fine-tuning may continue under the user's bounded AWS delegation. Do not claim perfect safety from training or heuristic guard rules. Owner's general AWS spending delegation remains on record, but does not justify arbitrary new GPU use. Read `experiments/exp002/EVALUATION.md`.
