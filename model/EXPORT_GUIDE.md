# Exporting the independent AI Tận Thế 0.6B model

**Status:** Reproducible tooling, **not yet an exported or Android-tested checkpoint**. No adapter weights, GGUF binary, full HF model or APK are committed to GitHub.

The model is a fine-tuned **Qwen/Qwen3-0.6B**, not a Vietnamese foundation model created from scratch. EXP-003 is research-only and is known to produce dangerous factual answers. Do not claim it is reliable emergency guidance.

## Source artifact (private S3)

Latest candidate: SageMaker job `lastsignal-lora-v2-20261121-a`; archive:

`s3://lastsignal-ml-791316000494-us-east-1/results/lastsignal-lora-v2-20261121-a/output/model.tar.gz`

The EXP-001 adapter is a different checkpoint. Use the correct archive to avoid mixing versions. AWS Core can generate a short-lived S3 download link in an authorized environment; **never commit the signed URL**. Do not place model binaries in Git.

## Step 1 — verify the downloaded archive (pure Python)

```sh
python model/export_adapter.py \
  --adapter-archive /private/path/to/model.tar.gz \
  --output-dir /tmp/lastsignal-verified \
  --verify-only
```

This checks expected PEFT files, model identity, entry types and sizes; writes `manifest.json` with SHA256 checksums. It does not load weights, prove that they are numerically valid, or download Qwen.

Run `python -m unittest tests.test_export_adapter -v` for six **no-torch smoke tests**. These fixture tests **do not establish** that merging or GGUF conversion works on a full model.

## Step 2 — merge LoRA into pinned Qwen base (local computer)

Install dependencies in an isolated Python environment (experiment used `transformers==4.55.4` and `peft==0.17.1`; install compatible Torch, Accelerate and safetensors for the local machine). Budget several GB free RAM/disk, not just the ~9 MB adapter.

```sh
python model/export_adapter.py \
  --adapter-archive /private/path/to/model.tar.gz \
  --output-dir /tmp/lastsignal-merged
```

It downloads `Qwen/Qwen3-0.6B` **pinned to HF revision `c1899de289a04d12100db370d81485cdf75e47ca`**, unless already cached. The script uses CPU float32 for the merge and saves a local float16 HF directory. No upload, AWS GPU or cloud inference is triggered.

## Step 3 — optional GGUF + Q4_K_M quantization

Build a locally pinned `llama.cpp` checkout, then provide its conversion script and `llama-quantize` binary:

```sh
python model/export_adapter.py \
  --adapter-archive /private/path/to/model.tar.gz \
  --output-dir /tmp/lastsignal-gguf \
  --convert-script /path/to/llama.cpp/convert_hf_to_gguf.py \
  --quantizer /path/to/llama.cpp/build/bin/llama-quantize
```

Outputs: `hf-merged/`, `model-f16.gguf`, `lastsignal-qwen3-0.6b-q4_k_m.gguf`, `manifest.json`. The exact converter/quantizer versions must be recorded; outputs must be loaded and checked with identical prompts before declaring success. See [Qwen's llama.cpp docs](https://github.com/QwenLM/Qwen3/blob/main/docs/source/run_locally/llama.cpp.md), [llama.cpp converter](https://github.com/ggml-org/llama.cpp/blob/master/convert_hf_to_gguf.py), and [PEFT merge API](https://huggingface.co/docs/peft/package_reference/peft_model).

## Remaining release gates

- [x] Pure-Python archive parser and fixture-based tests.
- [ ] Download and **verify the real EXP-003 archive** using `--verify-only`.
- [ ] Merge actual adapter and run output-equivalence spot checks.
- [ ] Convert/quantize actual merged model and confirm GGUF runtime outputs.
- [ ] Test on real Android (offline, RAM, token/s, heat, battery).
- [ ] Verify data provenance, upstream license/NOTICE, and model card.
- [ ] Publish optional separate Hugging Face model repo only when user decides to release experimental weights.

**The current README is an implementation guide, not evidence that the end-to-end export has completed.**
## EXP-004 confirmed exporter outcome

The separate bounded SageMaker export pipeline (source `experiments/exp004/export_v2_gguf.py`) has **actually converted and loaded** the real EXP-003 LoRA V2 as Q4_K_M GGUF on AWS. File size **396,704,608 bytes**, SHA256 `29e7b53c8385e11f11d51b18980a5574628291859c5b41c7a9ababeff9f9a353`, available **privately** in `s3://lastsignal-ml-791316000494-us-east-1/results/lastsignal-gguf-export-20261121-a/output/model.tar.gz`. See `experiments/exp004/RESULTS.md`.

This does not mean the *alternative local script in this guide* was executed end-to-end, nor has the exported binary been tested on Android or publicly published. The artifact is safe to use only as a **research checkpoint**, not authoritative emergency guidance.
