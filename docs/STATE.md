# AWS state — last verified 2026-11-21 (09:45 Asia/Bangkok, account checks)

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

## 2026-11-21 11:22 UTC — bounded AWS CPU-only web experiment (EXP-005)

[EXP-005 final](../experiments/exp005/RESULTS.md): attempts A/B/C on one ml.m5.2xlarge each, sequential and inference-only, terminal Failed/Completed/Completed; 335+330+340 = 1005 billable seconds. No new GPU, training/optimizer, endpoints, or active EC2. Final read-only check: 0 active training/processing/endpoints and EC2 reservations; 8 grants $217.91 posted / $217.39 estimated. Cost Explorer 21 Nov Usage/Credit rows were still absent at 11:14 UTC; reconcile later, no guarantee of offset. Same exact private EXP-004 GGUF; private evidence in job prefixes. No public artifact.

## 2026-11-21 12:40 UTC — bounded CPU evaluation EXP-006

[EXP-006 report](../experiments/exp006/RESULTS.md): `lastsignal-cpu-eval-v2-20261121-a`, ml.m5.2xlarge, Completed, **335 billable seconds** (12:33:58–12:39:33 UTC). Inference / non-generative audit only, no GPU, training, or endpoint. Same verified private V2 model. All local services stopped. Postflight observed zero active training, processing, endpoints or running EC2 in us-east-1. Eight credit grants: $217.91 posted / $217.39 estimated before and after. Preflight Cost Explorer 21 Nov aggregate estimated SageMaker Usage +$0.217391297 and matching Credit -$0.217391297; does not establish individual EXP-002–006 charges/offsets. Retained private S3 evidence and storage only; no new permanent compute.

## 2026-11-21 15:33 UTC — EXP-007 paired CPU evaluation

[EXP-007 result](../experiments/exp007/RESULTS.md): `lastsignal-cpu-pair-base-v2-20261121-a`, one ml.m5.2xlarge, Completed, 430 billable seconds; no training/GPU/endpoints. Both loopback model servers stopped; postflight zero active training, processing, endpoints and EC2 in us-east-1. Credit posted $217.91 / estimated $217.39 (8 grants) unchanged; prior estimated 21 Nov aggregate SageMaker Usage $0.217391297 matched Credit -$0.217391297 at preflight, not EXP-007 or per-job coverage. Private evidence only; conversion temporary. [Device Farm account check](AWS_ANDROID_TEST_OPTION.md): 1000 trial minutes remaining in us-west-2, no sessions/projects created.

## EXP-008 CPU-only (2026-11-21 15:58 UTC)

[EXP-008](../experiments/exp008/RESULTS.md): Completed, 354 billed seconds, one ml.m5.2xlarge, no GPU/optimizer/endpoints. Both local servers stopped; no active EC2/training/processing/endpoints scoped us-east-1. 8 grants $217.91 posted / $217.39 estimated; preceding estimated aggregate usage/credit matched; job-specific credit pending. No weights retained apart from preexisting private V2; private ordinary evidence only.

## EXP-009 English CPU-only (2026-11-21 16:09 UTC)

[EXP-009](../experiments/exp009/RESULTS.md): Completed, 350 billable seconds, single ml.m5.2xlarge. Both model servers stopped; postflight zero active training/processing/endpoints or EC2 in us-east-1. Eight credit grants $217.91 posted/$217.39 estimated. EXP-008+009 billed 704 seconds; no GPU/training/endpoint, no new permanent model storage. Prior estimated aggregate usage/credit matched, individual job credit application remains unconfirmed.

## EXP-010 — 2026-11-21 16:26 UTC

[EXP-010](../experiments/exp010/RESULTS.md): terminal Failed/harness PARTIAL, 345 billed CPU seconds. Model inference complete 72/72, translations not produced (download 403 and dependency incompatibility). No GPU/optimizer/endpoint. Both model servers stopped; postflight zero active training, processing, endpoints and EC2 in region. $217.91 posted/$217.39 estimated, individual credit offset pending. No weights retained. Corrective EXP-011 translation only.

## EXP-011 — 2026-11-21 16:35 UTC

EXP-011 completed, 139 CPU billed seconds, 64 valid translations: EnViT5 12/16 VI→EN + 15/16 EN→VI PASS, OPUS 5/16 + 6/16; both failed zero-material-change gate. Actual EnViT5/LFM 511.4 MB vs Qwen 396.7 MB; OPUS/LFM 384.1 MB but serious meaning errors. No translator promotion. Zero active compute, $217.39 estimated / $217.91 posted; individual offset pending. [Terminal report](../experiments/exp011/RESULTS.md). One ml.m5.2xlarge, max 1800s, actual 139 billed. Both candidates converted temporarily; no retained translator weights, GPU, LLM training/inference or endpoint. Preflight estimated eligible SageMaker credit $217.39 and daily estimated aggregate 21 Nov SageMaker usage/credit matching $0.217391297; not EXP-011-specific reconciliation. No permanent compute. Retained S3 code and private evidence only.

## 22 Nov 2026 04:34 Vietnam — G0.1 billing readback

G0.1: 22 Nov 04:34 VN readback, 8 grants $217.91 posted / $217.028699 estimated; observed 21 Nov UTC SageMaker aggregate by usage type $0.551060969 Usage matched Credit, including GPU $0.4208317139 and CPU $0.1286019707; per-job exact allocation pending. 13 terminal jobs, 5336 billed seconds total (~88.93min), zero active compute in us-east-1. [Detailed direct report](BILLING_RECONCILIATION_2026-11-22.md). Nov 19–21 UTC observed aggregate Usage $0.8793710299, Credit -$0.8793710303 (estimated, precision difference). 21 Nov CE charge $0.18 matched, S3 $0.0007082 matched. $0.361301 estimated decrease since $217.39, $0.881301 posted/estimated gap. No new compute, storage/CE API costs remain possible. Credit offset for each specific job is not established.

## 22 Nov 2026 07:25 VN — EXP-012 preflight and blocker

$217.91 posted / $217.028699 estimated and eligible, 0 active training/processing/endpoint/EC2 in us-east-1 at preflight. 21 Nov aggregate SageMaker Usage/Credit ±$0.551060969 still matched, 22 Nov CE no groups then. Private source stage `exp012/code/` connector repeated UNAVAILABLE, last successful read empty; final probe unavailable. No CreateTrainingJob submitted and no new paid compute by this turn. Exact final stage state not verified. See [EXP-012 report](../experiments/exp012/RESULTS.md).

## 22 Nov 2026 08:31 VN — EXP-012 closure

EXP-012 Completed: 325 billed CPU seconds, 96/96 nonempty replies / zero errors. Exact Qwen VI 13/32, Qwen EN 8/32, LFM EN 14/32; both-wording exact 6/16, 4/16, 5/16. All three 8/8 missing-information but 0/8 strict arithmetic, answerable unnecessary unknown 7/24, 22/24, 13/24. All fail development screen; no training, promotion or final score. Zero active compute, $216.724972 estimated/$217.91 posted, per-job credit pending. [Terminal evidence](../experiments/exp012/RESULTS.md). Source commit `dd75be50d9f48257d830574dfa65674acd3983f3`, exact stage/hash and verified artifacts, runtime 225.057s, 2400s cap, one ml.m5.2xlarge only. Preflight eligible credit $216.724972 and prior 21 Nov aggregate SageMaker Usage/Credit match, 22 Nov CE not posted at preflight. Both loopback model processes stopped, 0 active training/processing/endpoint/EC2 in us-east-1 postflight. Private S3 code/evidence retained; no claims of exact job-specific credit or no future charges.
