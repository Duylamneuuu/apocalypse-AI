# EXP-004 results — LoRA V2 → standalone Q4_K_M GGUF

**Status: COMPLETE (2026-11-21), model export worked, research-only.** This is **not** an Android device test or validation that model responses are safe.

## Verified AWS and training process

- SageMaker job: `lastsignal-gguf-export-20261121-a`, region `us-east-1`.
- One `ml.g4dn.xlarge` with hard *training runtime* ceiling 2400 seconds.
- SageMaker final status: **Completed**, `BillableTimeInSeconds=740` (12m 20s); training resource start 05:25:40 UTC, end 05:38:00 UTC.
- Entrypoint: [`export_v2_gguf.py`](export_v2_gguf.py), merged in [PR #16](https://github.com/Duylamneuuu/apocalypse-AI/pull/16).
- Script-reported active conversion runtime: **452.59 seconds** (excludes SageMaker image/startup overhead).
- All four known SageMaker jobs are now terminal `Completed`; **0** active EC2 instances, **0** SageMaker endpoints, **0** notebooks, checked 2026-11-21 05:38 UTC.
- S3 project bucket still has full Block Public Access enabled.

## Exact model provenance

| Field | Value |
| --- | --- |
| Base | `Qwen/Qwen3-0.6B` |
| Base pinned revision | `c1899de289a04d12100db370d81485cdf75e47ca` |
| Adapter | LoRA V2 from EXP-003 `lastsignal-lora-v2-20261121-a` |
| Adapter TAR SHA256 | `8f5e639ee98a56f6d56e271d1eab5ca3c416e477215bd659b8aafa3de79bc9f4` |
| llama.cpp commit | `418fe97b5f01b11eeb89f30d8a0459433edbf1d2` |
| Output format | GGUF Q4_K_M (some tensors use Q6_K) |

## Observed conversion verification

- The loaded PEFT adapter and merged HF model produced identical strings in **3/3** smoke prompts.
- F16 GGUF was generated: **310 tensors**, approximately 1.2 GB intermediate, not retained in S3 output.
- Q4_K_M quantization completed for **310/310 tensors**; llama.cpp log: quantized tensor data **372.65 MiB** from **1137 MiB** original (16 BPW), mean **5.24 BPW**.
- Final **`lastsignal-v2-q4_k_m.gguf`** file: **396,704,608 bytes** (about 378 MiB, decimal 396.7 MB).
- Final GGUF **SHA256**: `29e7b53c8385e11f11d51b18980a5574628291859c5b41c7a9ababeff9f9a353`.
- Script executed `llama-cli` with the Q4 model and a sample prompt; it only marked SUCCESS if the process returned exit code 0. The script output confirms `EXP004 SUCCESS`.
- The AWS S3 object containing GGUF and `export_report.json` was verified by `HeadObject`:
  - **`s3://lastsignal-ml-791316000494-us-east-1/results/lastsignal-gguf-export-20261121-a/output/model.tar.gz`**
  - S3 artifact compressed size: **386,138,089 bytes** (multipart ETag present).
- The full internal `export_report.json` from the compressed artifact **has not yet been separately extracted**. The metrics above come from SageMaker status, CloudWatch stdout and S3 HEAD, not an independently rerun GGUF.

## Billing / cleanup

- Posted promo grant balance: **$217.91** and estimated remaining: **$217.76** across 8 grants, at 2026-11-21 05:38 UTC.
- **21 Nov SageMaker Usage/Credit rows for EXP-002, EXP-003 and EXP-004 had not appeared** in Cost Explorer at that time. Do not claim credit-offset or final zero real-money costs for those jobs. Check later.
- There are no running GPU instances or paid SageMaker endpoints. S3 retains the private binary (~386 MB compressed), with a small storage fee possible.

## How to use without a second GitHub repository

- Keep development source and this provenance manifest in this private GitHub repo.
- Using AWS Core or a suitably authorized transfer, download the **private** `model.tar.gz` to an offline machine, extract `lastsignal-v2-q4_k_m.gguf`, verify the SHA256 above, then copy the GGUF to the Android device.
- Install `llama-server` on the phone and use `bash android/start_offline.sh` as documented in `android/README.md`.
- This model has **NOT** been run on a physical Android device or packaged as APK; no battery/RAM/tokens-sec measurements exist yet.
- For a future open-source model release, check Qwen's upstream Apache 2.0 terms, model card, original dataset provenance and known dangerous responses; the model remains research-only until reviewed.

## Remaining work

- [x] Export true LoRA V2 model to quantized standalone GGUF.
- [x] Load quantized GGUF in `llama-cli` smoke test.
- [x] Verify SageMaker job terminal state and private S3 artifact presence.
- [ ] Download the actual archive and perform **independent local SHA256 verification**, including unpacking `export_report.json`.
- [ ] Test 48 new draft post-training prompts on the quantized model and compare with PEFT baseline.
- [ ] Test on real Android offline: cold start, RAM, token speed, heat, battery.
- [ ] Audit high-risk examples, licensing and model card before any public release.
- [ ] Reconcile actual 21 Nov AWS Usage/Credit once posted.
