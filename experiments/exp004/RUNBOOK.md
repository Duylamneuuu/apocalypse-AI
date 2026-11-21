# EXP-004 — Export LoRA V2 into offline Q4_K_M GGUF

**Objective:** Obtain a genuinely **loadable model file**, not only a trained PEFT adapter. This is a single one-time research-only SageMaker job. It **does not train** new weights or publish anything.

## Inputs

- Pinned Qwen base: `Qwen/Qwen3-0.6B` revision `c1899de289a04d12100db370d81485cdf75e47ca`
- Private EXP-003 adapter: `s3://lastsignal-ml-791316000494-us-east-1/results/lastsignal-lora-v2-20261121-a/output/model.tar.gz`
- Input artifact checked earlier: 12,548,220 bytes; SHA256 `8f5e639ee98a56f6d56e271d1eab5ca3c416e477215bd659b8aafa3de79bc9f4`.
- Pinned llama.cpp revision: `418fe97b5f01b11eeb89f30d8a0459433edbf1d2`, verified from upstream GitHub on 2026-11-21.
- Export script: `experiments/exp004/export_v2_gguf.py`. Reads only the required adapter files, checks model identity, pins base revision.
- No new data and no new fine-tuning.

## Conversion sequence

1. Load source LoRA and pinned HF base into GPU; save sample responses.
2. `merge_and_unload(safe_merge=True)`; record same-prompt HF comparisons.
3. Save merged float16 HF model temporarily; do **not** upload bulky intermediate weights.
4. Download and check out pinned llama.cpp, convert HF to F16 GGUF.
5. Build CPU `llama-quantize` and `llama-cli` within the job; quantize F16 GGUF to **Q4_K_M**.
6. Actually load the Q4_K_M file in `llama-cli` and generate a short smoke response.
7. Save **only quantized GGUF and `export_report.json`** to encrypted private S3 job artifact, avoiding persistent endpoint.

## AWS safety/cleanup

- Proposed job name: `lastsignal-gguf-export-20261121-a`, one `ml.g4dn.xlarge`, bounded `MaxRuntimeInSeconds=2400`, one instance and no endpoint.
- Expected GPU compute, if 40 min charged at prior rate ~$0.736/hr: **approximately $0.49**, plus overhead/storage. This is **not a hard dollar cap** and credit application must be verified.
- Check `DescribeTrainingJob` terminal status, no duplicate job and no running endpoint. Data transfer and storage are billable as applicable.
- Previous EXP-002/003 Usage/Credit for 21 Nov remained **unposted** when last checked; do not assume those offsets are guaranteed.

## PASS conditions

- [ ] TrainingJob reports `Completed`.
- [ ] Model artifact has `lastsignal-v2-q4_k_m.gguf` and `export_report.json`.
- [ ] GGUF bytes >80 MB, has checksum and loadable `llama-cli` smoke output with return code 0.
- [ ] Adapter-vs-merged HF probes captured.
- [ ] Provenance: exact base revision, pinned llama.cpp commit and checksum in report.
- [ ] No active compute/endpoint after completion.
- [ ] GitHub `docs/WORK_HANDOFF.md` and Issue #13 updated with actual observed result.

## Important limitations

This is a conversion and compatibility experiment, **not** model quality validation. Passing a smoke test does not make V2 safe for water/food/medical/fire or other survival decisions. The runtime-generated GGUF has not been installed or evaluated on a physical Android device. Do not publish or claim emergency-grade reliability.

## Confirmed completion (2026-11-21 UTC)

- [x] SageMaker status `Completed` and `BillableTimeInSeconds=740`.
- [x] GGUF final 396,704,608 bytes and SHA256 `29e7b53c8385e11f11d51b18980a5574628291859c5b41c7a9ababeff9f9a353` reported by export script.
- [x] Adapter/HF 3/3 exact probe strings; llama-cli Q4 smoke exit status 0.
- [x] Private S3 compressed model artifact HEAD exists (386,138,089 bytes).
- [x] No active GPU, endpoint or notebook after job terminal state.
- [ ] Independent unpack + check full report and Android on-device inference.
- [ ] Cost Explorer 21 Nov billed Usage/Credit offset: **not yet present at 05:38 UTC**.

See [results](RESULTS.md) for accurate final state. Historical checkboxes higher in this file are pre-run template, superseded by this section.
