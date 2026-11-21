# Lab notebook — reproducibility first

## EXP-000 · EC2 smoke test · 2026-11-20

- Instance: `i-0ba370744bc992215`, EC2 `g4dn.xlarge`, `us-east-1`.
- GPU detection: NVIDIA PCI device found in Linux system. This is not a CUDA benchmark.
- Lifecycle: terminated; EBS volume deleted.
- **Billing confirmed 21 Nov:** `BoxUsage:g4dn.xlarge` Usage `$0.011835`, matching Credit `-$0.011835`. EBS gp3 Usage `$0.0001148148`, Credit `-$0.0001148152` (precision difference). Data flagged Estimated.
- Result: **GPU provisioning PASS; observed EC2 compute + EBS promotional credit offset PASS.**

## EXP-001 · SageMaker LoRA pilot · 2026-11-20

- Training job: `lastsignal-lora-pilot-20261120-a`.
- GPU: SageMaker `ml.g4dn.xlarge` (NVIDIA T4).
- Model: `Qwen/Qwen3-0.6B`; LoRA adapter.
- Data: 55 synthetic prototype Q&A pairs; 10 holdout; training script uses 3 example generations for quick before/after illustration.
- Status: **Completed**. `BillableTimeInSeconds=320`.
- Artifact: `s3://lastsignal-ml-791316000494-us-east-1/results/lastsignal-lora-pilot-20261120-a/output/model.tar.gz`.
- Historical training source and job details: [`../experiments/exp001/train.py`](../experiments/exp001/train.py), [`../experiments/exp001/RUNBOOK.md`](../experiments/exp001/RUNBOOK.md). Synthetic datasets are under `../data/prototype-v1/`.
- Billed SageMaker usage: `$0.0655060461`; promotional credit: `-$0.0655060461` in estimated Cost Explorer daily data.
- **Output review on 21 Nov:** adapter and tokenizer files verified in existing model archive. Three saved before/after responses showed shorter answers and a corrected GPS/4G misconception, but vague or off-topic explanations remained. Overall quality improvement is **INCONCLUSIVE** (3 prompts; no full benchmark). See [`../experiments/exp001/EVALUATION.md`](../experiments/exp001/EVALUATION.md). Factual safety and Android compatibility remain unverified.

## Template for the next experiment

- Hypothesis and approval; cost risk/target
- Date, region, GPU/instance, role and code commit
- Exact model revision and license; dataset checksums and source licensing
- Train/eval protocol, metrics, baseline outputs and modified outputs
- Runtime/termination, artifacts, cleanup verification
- Cost Explorer Usage/Credit rows and remaining uncertainty
- Result: improve / reject / test further

*Do not start another paid experiment just to fill in this log.*
