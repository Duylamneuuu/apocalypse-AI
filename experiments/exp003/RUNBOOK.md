# EXP-003 — Qwen3-0.6B SFT-v2 research pilot

**Submission verified:** SageMaker accepted the job on 2026-11-21 04:54 UTC. **Status will be updated after actual completion; do not claim a model improvement yet.**

## Why this run exists

EXP-002 showed that the first 55-example LoRA did not clearly improve overall answers. EXP-003 tests whether 141 deliberately varied Vietnamese examples, including constraint/negation, arithmetic, offline-capability honesty and source-linked general survival facts, are a better small-model training signal.

**Research-only:** Not expert-reviewed emergency guidance; no model release authorized from these results alone. The V1 benchmark has informed this data design and is now considered a development set, **not a blind final test**.

## Fixed inputs

- Base: `Qwen/Qwen3-0.6B` at revision `c1899de289a04d12100db370d81485cdf75e47ca`.
- LoRA: rank 8, alpha 16, dropout 0.05, attention q/k/v/o, FP16.
- Code: `experiments/exp003/train_v2.py` (S3 `exp003/code/train_v2.py`).
- Training: `experiments/exp003/train.jsonl` — **116** examples, S3 SHA256 `5735d04ac99da6a6ab2efae760cb44e6f71907fb2c895009f3f7fd35280f252f`.
- Validation: `experiments/exp003/validation.jsonl` — **25** examples spanning all 8 categories, S3 SHA256 `56a3a960231864d8bbe7fe4786a79c5e4cf735294e9701febbedbaeabbf08e19`.
- Development probes: `experiments/exp003/dev_20.jsonl` — **20** selected V1 questions, S3 SHA256 `6ed20481195aa564e92d85beee8017d268d298619be01d5840a2c7ccaa3c7950`.
- Split rule: the three paraphrases from each initial source seed **always land in the same train or validation set**, no group leakage. Distinct arithmetic variations are split separately. These are not independent benchmark measurements.

## AWS job

- Job name: `lastsignal-lora-v2-20261121-a`
- Region: `us-east-1`; one SageMaker `ml.g4dn.xlarge` GPU (NVIDIA T4).
- Docker: `763104351884.dkr.ecr.us-east-1.amazonaws.com/huggingface-pytorch-training:2.5.1-transformers4.49.0-gpu-py311-cu124-ubuntu22.04`.
- S3 bucket: `lastsignal-ml-791316000494-us-east-1` (private).
- Output prefix: `s3://lastsignal-ml-791316000494-us-east-1/results/`
- SageMaker max runtime: **1800 seconds**, one instance, no always-on endpoint.
- Training script max optimizer steps: 60, gradient accumulation 4, learning rate 0.0001, eval every 20 steps.
- Targeted compute cost: under ~$0.40 at previous observed rate if within 1800s. **Not a hard money cap**, does not include all incidental charges; actual Cost Explorer Usage/Credit offset must be checked later.

## Evaluation protocol

Generate baseline responses before training and new-adapter responses afterward, on the exact same 20 dev prompts, with fixed system text, greedy generation, max 96 tokens. Store all raw text, timing, training+validation metrics, model/data revision, adapter and tokenizer in `exp003_report.json` and model artifact. Compare common-failure patterns and do not call lower loss or shorter text "safer".

## Cleanup and follow-up

- [ ] Verify `Completed`, `Failed` or `Stopped` via `DescribeTrainingJob`, including failure reason and billable seconds.
- [ ] Verify S3 artifact and parse `exp003_report.json` from it.
- [ ] Manually review the 20 before/after answers and relevant safety mistakes.
- [ ] Confirm no active GPU or paid endpoint.
- [ ] Confirm Usage/Credit offset after AWS billing catches up; if charge not offset, pause **new** experiments.
- [ ] Update `docs/WORK_HANDOFF.md` and `docs/STATE.md` with outcomes and cost.

## Important limitation

The 141 candidate examples were **not independently expert/source reviewed**. This run is a deliberately small research pilot to measure whether training mechanics help. Do not publish model weights as trustworthy emergency advice based only on these outputs.
