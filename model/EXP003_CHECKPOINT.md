# EXP-003 checkpoint manifest — AWS read-only verification

Checked 2026-11-21 (UTC) using AWS Core S3 GetObject with byte-range retrieval. **No new GPU job.**

- SageMaker training job: `lastsignal-lora-v2-20261121-a`
- Private S3 object key: `results/lastsignal-lora-v2-20261121-a/output/model.tar.gz`
- Compressed archive size: **12,548,220 bytes**
- Archive SHA256: `8f5e639ee98a56f6d56e271d1eab5ca3c416e477215bd659b8aafa3de79bc9f4`
- Verified members:
  - `adapter_model.safetensors`: **9,204,512 bytes**
  - `adapter_config.json`: 877 bytes
  - tokenizer and chat-template files, `exp003_report.json`.
- Parsed LoRA settings: `base_model_name_or_path = Qwen/Qwen3-0.6B`, `peft_type=LORA`, `r=8`, `lora_alpha=16`.
- Model revision used in EXP-003 training: `c1899de289a04d12100db370d81485cdf75e47ca` (from training script/report; not necessarily recorded inside `adapter_config.json`).

**Verified:** object exists, gzip/TAR is readable, expected model identity and adapter file sizes are present.

**Not yet verified:** numerical safetensors validity, merge into full Qwen weights, float16 HF export, llama.cpp GGUF conversion, Q4_K_M quantization, Android device inference, correctness of answers.

The local `model/export_adapter.py --verify-only` script is designed to provide an independent checksum/metadata check once the S3 object is downloaded. It has six **fixture-based local unit tests**; do not claim those tests validate the real adapter.

**Research-only:** EXP-003 still produced dangerous factual errors. Do not promote as emergency advice.
