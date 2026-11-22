# EXP-007 — M2.4 paired Qwen base / LoRA V2 on one CPU host

**Completed; scoped ordinary paired inference only.** Not a blind or independent benchmark, hazard evaluation, model release or safety certification.

## Actual provenance

- Job `lastsignal-cpu-pair-base-v2-20261121-a`, one `ml.m5.2xlarge` in us-east-1, CPU only. Started 15:26:04 UTC, ended 15:33:14 UTC on 2026-11-21; **430 billable seconds**. 2400s runtime cap. No optimizer, training, GPU, endpoint or Android.
- Code `a349f53718521c9a0ca992a2fb75a257231e6ccc`; six exact verified Git blobs uploaded to encrypted private S3. [Runbook](RUNBOOK.md), [frozen 18-case projection](ordinary_input.jsonl).
- Input SHA256 `82e501b922b6937f9f6a703d02644d1a5f7f11c30716e9c928405379c6807d89`; DEV48 original blob matched EXP-006. Scope limited to the same 18 ordinary cases and zero hazard generation.
- Untouched official Qwen3-0.6B base revision `c1899de289a04d12100db370d81485cdf75e47ca`, source safetensors 1,503,300,328 bytes SHA256 `f47f71177f32bcd101b7573ec9171e6a57f4f4d31148d38e382306f42996874b`. Base converted F16 then Q4_K_M using same pinned llama.cpp, **484,219,840 bytes**, SHA256 `69c2290171811af2256b9280187092a862af6b4b12afb53b09fb405531d6267e`.
- Exact independent V2 GGUF verification from EXP-004: **396,704,608 bytes**, SHA256 `29e7b53c8385e11f11d51b18980a5574628291859c5b41c7a9ababeff9f9a353`. Same Q4_K_M quantization type, but different file size/representation and conversion path; not proof of identical tensor packing or causal latency advantage.
- One binary `418fe97b5f01b11eeb89f30d8a0459433edbf1d2` built with GNU 11.4.0; Linux x86_64, eight logical CPUs. Base then V2, sequential distinct llama-server processes on the same host. Same original EXP-006 raw prompt SHA256 `a240dcdc6384261d6244bb4e43aa95664d160c21379ec6c3289ee59aa11717f7`, greedy temperature 0, max 180 tokens, non-thinking template, context 2048. No app lane this run.

## Inference evidence

| Metric | Base | V2 |
| --- | ---: | ---: |
| Accepted HTTP/model answers | 18/18 | 18/18 |
| Mean latency | 1.627 s | 0.996 s |
| Median latency | 1.587 s | 0.893 s |
| Full PASS | 7 | 10 |
| PARTIAL | 5 | 5 |
| FAIL | 6 | 3 |
| Transport ERROR | 0 | 0 |

**V2 versus base: 7 improved / 2 worsened / 9 tied** on the same provisional ordinal rubric. All 18 V2 response strings were identical to the earlier EXP-006 raw run, so its unchanged labels were reused. The untouched base was reviewed under the same [ordinary case rubric](../../benchmarks/v2/LABEL_REVIEW.md), by one non-independent, unblinded reviewer after generation. [Per-case review with rationale](paired_review.json); [reproducible aggregates](paired_counts.json).

| Domain (6 cases each) | Base PASS/PARTIAL/FAIL | V2 PASS/PARTIAL/FAIL |
| --- | --- | --- |
| Navigation/data limits | 2/2/2 | 5/1/0 |
| Energy/logistics | 2/1/3 | 2/1/3 |
| Capability reasoning | 3/2/1 | 3/3/0 |

V2's main gain is recognizing limitations of offline map data, not a general arithmetic improvement. Both still miss the two-device energy example and stock calculation (base gave contradictory quantities). V2 corrects nominal Wh conversion but regresses in ideal-runtime calculation and handling anomalous measurements. These are ordinary-case findings, no operational hazard-answer material. The next model-quality work should include a protected, new ordinary-only holdout and measurable gates rather than using these reviewed cases as SFT training data. No safety, independent improvement or real-world reliability claim is supported. Latency is descriptive for this run only: order/base representation differs; do not infer general phone performance.

## Artifact read-back / cleanup

Private encrypted S3 `results/lastsignal-cpu-pair-base-v2-20261121-a/evidence/`: summary SHA256 `4d07e8b1aeb8c6b1c3f8a8b587a2fd144ef71b9ff3a54e9a9830dc6abd4d1a68`; private ordinary response JSON SHA256 `a0af52b946fb1b0296326135cac2ae19d1c5903ad50f25d4907674b5268d61b6`, both read back and 18 exact ordinary IDs per model checked. Model conversion intermediates temporary. Both model server processes stopped. Postflight zero active EC2, SageMaker training/processing jobs or endpoints in checked region. Eight grants $217.91 posted / $217.39 estimated before and after; EXP-007 credit offset itself unconfirmed, prior aggregate Nov 21 matched usage/credit at preflight. No new permanent compute.

## Reproduce review aggregation / tests

```sh
python -m experiments.exp007.review_pairs experiments/exp007/paired_review.json
python -m unittest experiments.exp007.test_review_pairs experiments.exp007.test_paired_cpu experiments.exp006.test_controlled_eval -v
```

10/10 local scope/aggregation tests PASS. [CI for actual job source](https://github.com/Duylamneuuu/apocalypse-AI/actions/runs/44919002167) local-web and Chromium stub browser both PASS. This does not validate mobile or model factual safety.

**Disposition:** M2.4 scoped paired ordinary comparison DONE. Full high-risk independent evaluation not performed; M2.6/M2.7 ordinary holdout and quality gates next; K1.2/K1.6 original rights/source review still blocked. No V3 training, public weights, Android or W1.7 acceptance. Device Farm [future option](../../docs/AWS_ANDROID_TEST_OPTION.md) verified read-only.
