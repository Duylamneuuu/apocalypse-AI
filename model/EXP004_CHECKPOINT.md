# Private research model binary — LoRA V2 Q4_K_M checkpoint

**The trained AI Tận Thế model is now actually merged and quantized, but is NOT publicly downloadable or certified as safe.**

- **Filename:** `lastsignal-v2-q4_k_m.gguf`
- **Size:** 396,704,608 bytes (~378 MiB).
- **SHA256:** `29e7b53c8385e11f11d51b18980a5574628291859c5b41c7a9ababeff9f9a353`
- **Private S3 archive:** `s3://lastsignal-ml-791316000494-us-east-1/results/lastsignal-gguf-export-20261121-a/output/model.tar.gz`
- **Source:** Qwen3-0.6B at pinned revision `c1899de289a04d12100db370d81485cdf75e47ca`, merged with EXP-003 LoRA; pinned llama.cpp `418fe97b5f01b11eeb89f30d8a0459433edbf1d2`.
- **Validation:** PEFT adapter ↔ merged HF 3/3 same output text; llama-cli successfully opened/inferred the real Q4_K_M GGUF; **not checked on Android**.
- **Evidence and exact job details:** [EXP-004 results](../experiments/exp004/RESULTS.md), [source](../experiments/exp004/export_v2_gguf.py) and [runbook](../experiments/exp004/RUNBOOK.md).

No GGUF binary was added to GitHub because model weights are large and would bloat repository history. To transfer the binary use authorized S3 private download / short-lived presigned URL and verify checksum on the receiving device.

**Research-only warning:** EXP-003 still produced serious mistakes about contaminated water, indoor combustion/CO and other high-risk topics. This artifact can be used for model-development experiments, not as authoritative survival advice. Qwen's original base model is not the user's from-scratch creation.
