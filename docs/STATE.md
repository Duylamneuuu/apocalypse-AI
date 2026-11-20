# AWS state — last verified 2026-11-20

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
- At last Cost Explorer check, no EC2 Compute Usage/Credit entry for this instance had appeared. **Not yet confirmed separately.**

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
- Last read: posted remaining `$217.91`; estimated remaining around `$217.81`.
- Cost Explorer also showed $0.03 fee offset by credit and a small S3 charge offset, as of 20 Nov.
- Credit and bills can lag/adjust; do not promise zero card charges for unverified future workloads.

## Observed resource status

At last inspection in `us-east-1`: zero running EC2 instances, no active SageMaker training jobs, no endpoints or notebook instances. S3 and IAM setup retained.

## Permission/budget rule

**Never create another billable GPU job or always-on resource without explicit owner authorization.** Budgets are alerts, not hard caps. Set runtime cap and verify cleanup after any approved run.
