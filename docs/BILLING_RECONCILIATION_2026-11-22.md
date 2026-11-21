# G0.1 — Billing reconciliation, 22 Nov 2026 (Vietnam time)

Observed directly through AWS Billing, Cost Explorer and SageMaker APIs on **2026-11-21 21:34 UTC / 04:34 on 22 Nov in Vietnam**. Cost Explorer daily boundaries are UTC and the returned figures are **estimated**, not a finalized invoice.

## Credits

| Metric | USD |
|---|---:|
| 8 promotional grants, original total | 230.000000 |
| Posted remaining | 217.910000 |
| Estimated remaining | 217.028699 |
| Posted minus estimated | 0.881301 |
| Change from previous $217.39 estimate | -0.361301 |
| Estimated eligible for SageMaker | 217.028699 |

Original minus estimated balance is $12.971301 across the account/grants, not solely LastSignal. The $50 caution threshold has not been reached. Eligibility is not a promise of future coverage.

## Cost Explorer (observed daily estimates)

| UTC date | Usage (USD) | Credit (USD) | Net (USD) |
|---|---:|---:|---:|
| 2026-11-19 | 0.0000400000 | -0.0000400000 | 0 |
| 2026-11-20 | 0.1475618609 | -0.1475618613 | -0.0000000004 |
| 2026-11-21 | 0.7317691690 | -0.7317691690 | 0 |
| Total | 0.8793710299 | -0.8793710303 | -0.0000000004 |

The residual is a reporting precision difference. 21 Nov observed SageMaker $0.551060969 in Usage with matching negative Credit, broken down by recorded usage type:

| Usage type | Usage USD | Credit USD |
|---|---:|---:|
| USE1-Train:ml.g4dn.xlarge | 0.4208317139 | -0.4208317139 |
| USE1-Train:ml.m5.2xlarge | 0.1286019707 | -0.1286019707 |
| USE1-Train:VolumeUsage.gp2 | 0.0016272844 | -0.0016272844 |

Other 21 Nov estimates: Cost Explorer API $0.18, S3 $0.0007082, each matching credit; zero other observed net service costs. Cost Explorer API fees for Nov 20–21 total $0.25 observed, so use the existing monitoring cadence rather than frequent paid reconciliation queries. Nov 20 EC2 compute $0.011835, EC2-Other $0.0001148148 and SageMaker $0.0655060461 matched corresponding credits (tiny rounding on EC2-Other).

## Actual billed SageMaker durations (not invoice attribution)

| Job | Type | Terminal status | Billed seconds |
|---|---|---|---:|
| lastsignal-cpu-translation-20261121-b | ml.m5.2xlarge | Completed | 139 |
| lastsignal-cpu-dual-language-20261121-a | ml.m5.2xlarge | Failed | 345 |
| lastsignal-cpu-lite350-en-20261121-a | ml.m5.2xlarge | Completed | 350 |
| lastsignal-cpu-lite350-20261121-a | ml.m5.2xlarge | Completed | 354 |
| lastsignal-cpu-pair-base-v2-20261121-a | ml.m5.2xlarge | Completed | 430 |
| lastsignal-cpu-eval-v2-20261121-a | ml.m5.2xlarge | Completed | 335 |
| lastsignal-cpu-web-smoke-20261121-c | ml.m5.2xlarge | Completed | 340 |
| lastsignal-cpu-web-smoke-20261121-b | ml.m5.2xlarge | Completed | 330 |
| lastsignal-cpu-web-smoke-20261121-a | ml.m5.2xlarge | Failed | 335 |
| lastsignal-gguf-export-20261121-a | ml.g4dn.xlarge | Completed | 740 |
| lastsignal-lora-v2-20261121-a | ml.g4dn.xlarge | Completed | 445 |
| lastsignal-benchmark100-20261121-a | ml.g4dn.xlarge | Completed | 873 |
| lastsignal-lora-pilot-20261120-a | ml.g4dn.xlarge | Completed | 320 |

13 jobs, 11 Completed and 2 Failed. GPU total 2378s (39.63min), CPU total 2958s (49.30min), combined 5336s (88.93min, 1.4822 instance-hours). The daily CE amounts are aggregate by usage type and may lag behind completed jobs; they cannot be allocated to individual jobs as confirmed invoice costs. No exact per-job offset claim. See [AWS STATE](STATE.md).

## Closure

Observed in us-east-1: zero active EC2 instances, SageMaker training jobs, processing jobs or endpoints. No new compute launched during this session. Retained private S3 objects may continue to incur minor charges; Billing/CE queries themselves can be billable. Continue existing scheduled credit monitor; keep CPU/GPU experimentation evidence-driven, no persistent endpoints, no new paid GPU jobs before model evaluation gates.
