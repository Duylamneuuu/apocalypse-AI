# AWS state — last verified 2026-11-22 (billing and scoped compute checks)

Account/region: primary experiments in `us-east-1`. Verification below is scoped to observed resources; do not assume all other regions are empty.

## Persistent setup

- Bucket: `lastsignal-ml-791316000494-us-east-1` — Block Public Access, AES256, bucket versioning enabled.
- IAM role: `LastSignalSageMakerTrainingRole`, scoped to project S3 objects and required logging.
- S3 objects include:
  - `s3://lastsignal-ml-791316000494-us-east-1/code/v1/train.py`
  - `s3://lastsignal-ml-791316000494-us-east-1/data/v1/train.jsonl` — 55 synthetic Q&A pairs, **not fact-reviewed**
  - `s3://lastsignal-ml-791316000494-us-east-1/data/v1/eval.jsonl` — 10 held-out prompts
  - `s3://lastsignal-ml-791316000494-us-east-1/results/lastsignal-lora-pilot-20261120-a/output/model.tar.gz` — ~12.5 MB
- Retained S3 objects/versioning have possible low ongoing storage costs.

The historical script and synthetic prototype datasets have also been copied into GitHub at `experiments/exp001/train.py` and `data/prototype-v1/` for reproducibility. GitHub stores source code and small datasets, not model weights.

## Experiment EC2

- Instance: `i-0ba370744bc992215` (`g4dn.xlarge`).
- PCI NVIDIA device found; no `nvidia-smi` CUDA inference benchmark.
- State `terminated`; EBS `vol-0d376ab5612a186e2` deleted.
- **Confirmed 21 Nov:** Cost Explorer daily 20 Nov `BoxUsage:g4dn.xlarge` Usage `$0.011835`; matching Credit `-$0.011835`. Net EC2 compute `$0.00` on estimated bill.
- EBS gp3 `EBS:VolumeUsage.gp3` Usage `$0.0001148148`; Credit `-$0.0001148152` (small precision difference).

## Experiment SageMaker

- Job `lastsignal-lora-pilot-20261120-a`, `ml.g4dn.xlarge`, NVIDIA T4.
- Model: `Qwen/Qwen3-0.6B`; LoRA 55 train, 10 eval, 3 spot-check generations coded.
- Training status `Completed`; billable 320 seconds; ended 2026-11-20 04:48:09 UTC.
- Model artifact saved to the S3 path above. Artifact content and result quality have not yet been reviewed.
- AWS Cost Explorer 20 Nov:
  - `USE1-Train:ml.g4dn.xlarge` Usage `$0.0655060461`
  - `USE1-Train:ml.g4dn.xlarge` Credit `-$0.0655060461`
  - Net for this GPU usage: `$0.00` in **estimated** data.

## Credits and other billing

- 8 active promotional credit grants.
- Last read 21 Nov: posted remaining `$217.91`; estimated remaining `$217.76` across eight active grants.
- Cost Explorer also showed $0.03 fee offset by credit and a small S3 charge offset, as of 20 Nov.
- Credit and bills can lag/adjust; do not promise zero card charges for unverified future workloads.

## Observed resource status

At 21 Nov check in `us-east-1`: zero active EC2 instances, SageMaker job `Completed`, no endpoints or notebook instances. S3 and IAM setup retained.

## Billing reconciliation 2026-11-21

The GPU compute tests are both offset by promotional credits in AWS Cost Explorer daily 20 Nov data: EC2 `$0.011835` offset by `-$0.011835`; SageMaker `$0.0655060461` offset by `-$0.0655060461`. EBS gp3 fee also offset. Cost Explorer data are **Estimated** and may adjust; only observed credits are confirmed, not blanket coverage of future spend.

## Permission/budget rule

**Never create another billable GPU job or always-on resource without explicit owner authorization.** Budgets are alerts, not hard caps. Set runtime cap and verify cleanup after any approved run.

## 2026-11-21 — EXP-003 training submitted (research only)

- Model remains **Qwen3-0.6B** pinned at HF revision `c1899de289a04d12100db370d81485cdf75e47ca`.
- Complete source and frozen inputs merged via PR #10: `experiments/exp003/train_v2.py`, `split_data.py`, `train.jsonl` (**116**), `validation.jsonl` (**25**, all 8 topics), `dev_20.jsonl` and `RUNBOOK.md`.
- SageMaker job `lastsignal-lora-v2-20261121-a` submitted to `us-east-1` on one `ml.g4dn.xlarge`, max runtime **1800 seconds**, no permanent endpoint. Last check 2026-11-21 04:58:40 UTC: **InProgress / Downloading**, no result yet. Track Issue #9.
- Before submission, credits: **$217.91 posted / $217.76 estimated**; no other active GPU. Cost Explorer still had no 2026-11-21 SageMaker Usage/Credit rows yet; historical GPUs were offset, but **this job's credit offset is unconfirmed**.
- Experiment S3 source keys: `exp003/code/train_v2.py`, `exp003/train/train.jsonl`, `exp003/validation/validation.jsonl`, `exp003/dev/dev_20.jsonl` in private `lastsignal-ml-791316000494-us-east-1`; artifact should appear under `results/lastsignal-lora-v2-20261121-a/output/` if successful.
- A single one-time automation is set to check EXP-003 status/artifact/cleanup and update repo if this chat does not finish evaluation: task `6b0124dbf6a081918e7ef8ecb50cae6c`.
- Data remain **candidate synthetic/source-topic-linked**, not expert validated. No model release, no claim of improvement until `exp003_report.json` is inspected and compared.

**Next:** Verify job terminal status and billable seconds, extract 20 before/after answers and training loss, review factual/critical cases, ensure no persistent resources, then update both `experiments/exp003/RUNBOOK.md` and Issue #9. If job failed, do not auto-submit a replacement without investigating.

## 2026-11-21 05:06 UTC — completed EXP-003 state

- SageMaker `lastsignal-lora-v2-20261121-a` is **Completed**, training start 04:56:49 UTC, end 05:04:14 UTC, **445 billable seconds**.
- Model artifact: `s3://lastsignal-ml-791316000494-us-east-1/results/lastsignal-lora-v2-20261121-a/output/model.tar.gz`, ~12.55 MB compressed, LoRA adapter and `exp003_report.json` verified.
- Base model Qwen3-0.6B, LoRA on 116 candidate training pairs, 25 validation; development probe outcomes are mixed, see `experiments/exp003/EVALUATION.md`.
- AWS inventory: **no active EC2**, no SageMaker endpoints/notebooks; all three listed training jobs Completed. No new compute needs shutdown.
- Billing 21 Nov Cost Explorer SageMaker Usage/Credit not yet visible as of 05:06 UTC. Credit posted $217.91, estimated $217.76. Historical 20 Nov credits covered previous EC2/SageMaker jobs. This **does not confirm** credit offset of the 21 Nov jobs.

## 2026-11-21 EXP-004 exported research checkpoint

- Training job `lastsignal-gguf-export-20261121-a` — `Completed`, 740 billable seconds, 1x `ml.g4dn.xlarge`; **0 active compute/endpoint** after completion.
- Standalone V2 GGUF Q4_K_M `lastsignal-v2-q4_k_m.gguf` 396,704,608 bytes, SHA256 `29e7b53c8385e11f11d51b18980a5574628291859c5b41c7a9ababeff9f9a353`. Script verified loaded by `llama-cli` in AWS.
- Private S3 compressed artifact: `s3://lastsignal-ml-791316000494-us-east-1/results/lastsignal-gguf-export-20261121-a/output/model.tar.gz`, 386,138,089 bytes.
- S3 Public Access Block: all 4 settings true. Credit posted $217.91, estimated $217.76 (8 grants), as of 05:38 UTC. **SageMaker 21 Nov Usage/Credit rows for EXP-002/003/004 still pending** in Cost Explorer. No blanket zero-charge assurance.
- Full provenance/limits: `experiments/exp004/RESULTS.md`.


## 2026-11-22 — EXP-002/003/004 billing reconciliation (estimated)

- AWS Core DescribeTrainingJob: all three Completed on 1x ml.g4dn.xlarge; EXP-002 873s, EXP-003 445s, EXP-004 740s, total 2,058 billable seconds (~0.571667 h).
- Cost Explorer UTC 2026-11-21 daily Amazon SageMaker, USE1-Train:ml.g4dn.xlarge: Usage 0.57178222 h / $0.4208317139; Credit -$0.4208317139; net $0.00. Aggregate usage matches the three jobs within ~0.42 seconds (not individual job cost attribution). Earlier pending rows are now visible and fully offset in the current estimated data.
- Other USE1 SageMaker rows: ml.m5.2xlarge Usage $0.3787824433 / Credit -$0.3787824433; gp2 volume Usage $0.0047929811 / Credit -$0.0047929812 (rounding). No uncovered SageMaker charge observed. All November account Usage $1.1850289533 / Credit -$1.1850289538, tax $0, estimated.
- Billing GetCredits: eight enabled promotional grants, $230 initial, $217.91 posted remaining, $216.724972 estimated remaining. Above $50 threshold. Free Tier grant $87.91 posted / $86.724972 estimated; other seven unchanged ($130 total).
- us-east-1 inventory: zero running/pending EC2, zero in-progress SageMaker training/processing/transform jobs, zero endpoints/notebooks. Persistent storage may still incur charges. No AWS resource created or launched.
- Billing gate: PASS for observed estimated rows only; Cost Explorer Estimated=true, final invoice may adjust. No guarantee of future coverage; existing experiment authorization and model/evaluation gates remain unchanged.
