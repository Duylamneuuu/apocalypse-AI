# AI Tận Thế 0.6B — standalone model track

**Priority:** Make this a real independent Vietnamese-oriented offline model experiment, not an app-only backend.

## Current factual state

- Base: [Qwen/Qwen3-0.6B](https://huggingface.co/Qwen/Qwen3-0.6B) (upstream Apache-2.0 listing; comply with its license and notices).
- EXP-001: experimental PEFT LoRA adapter trained on **55 synthetic Q&A examples**, SageMaker job completed; artifact remains in private S3 (see `docs/STATE.md`).
- EXP-002: baseline 100 responses + LoRA 100 responses. Shorter replies and a few improvements, but multiple **dangerous wrong answers**. See `experiments/exp002/EVALUATION.md`.
- We have **not** published the model to Hugging Face, merged the adapter into GGUF, or proven Android inference.

## Model work that matters

1. **Model quality:** group error patterns from EXP-002 (factual contradiction, hallucinated capabilities, bad Vietnamese, missing constraints, unsafe confidence, irrelevant advice) and verify labels before training.
2. **Better supervised data:** evidence-backed, diverse Vietnamese examples; teach appropriate refusal/uncertainty, correct mechanism, short practical explanation, multi-step planning. Avoid data leakage from benchmark V1.
3. **Fine-tune:** LoRA on 0.6B first, compare against unchanged base AND prior adapter. Track model revision, data hash, LoRA settings, steps, compute seconds, credit offset and all outputs.
4. **Portable weights:** adapter archive + runtime recipe first; merged quantized GGUF when ready, with consistency tests.
5. **Open-source release:** versioned Hugging Face model repo with model card, evaluation limits, license/NOTICE, training provenance, attribution, safety caveats, downloadable weights and clear startup guide.

## Release checklist (not yet satisfied)

- [ ] Independently test on a genuinely unseen frozen benchmark, including high-risk regressions.
- [ ] Record reproducible setup and exact Qwen base revision.
- [ ] Verify adapter/merged-model outputs and offline GGUF conversion.
- [ ] Ensure data and sources are publishable.
- [ ] Draft and review model card; include known failures.
- [ ] Explicitly distinguish Vietnamese fine-tuning by this project from original Qwen model authorship.

**Separate GitHub repo?** Not needed during iteration. Keep versioned model source in this repo; release weights separately on Hugging Face when actually ready.

## 2026-11-21 model export and reproducibility update

- [Offline export procedure](EXPORT_GUIDE.md): safe LoRA archive verification, PEFT merge into pinned base and optional llama.cpp GGUF Q4_K_M conversion; **code only, not yet full-model executed**.
- [EXP-003 checkpoint SHA256](EXP003_CHECKPOINT.md): private S3 artifact gzip/TAR parsed read-only, adapter model identity and contents confirmed.
- [Three-way 20-case comparison](../experiments/exp003/HEAD_TO_HEAD_20.md): Qwen base, LoRA V1, LoRA V2; identical baseline outputs on all 20 cases; ordinal means 0.50, 0.25 and 0.75 respectively. **Not blind, not expert certified.**
- 10/10 fixture unit tests for exporter/comparator passed in local Python; **no real weight merge or Android run claimed**.

## Exported standalone Q4_K_M checkpoint (2026-11-21)

- `lastsignal-v2-q4_k_m.gguf` generated from the actual EXP-003 LoRA V2 + pinned Qwen3-0.6B base; **396,704,608 bytes (~378 MiB)**; SHA256 `29e7b53c8385e11f11d51b18980a5574628291859c5b41c7a9ababeff9f9a353`.
- `llama-cli` opened the Q4_K_M GGUF and exited successfully in the SageMaker export job, **not on Android**. Private S3 archive verified.
- [Exact manifest](EXP004_CHECKPOINT.md), [job results](../experiments/exp004/RESULTS.md) and [offline runbook](../android/README.md). Keep large weights out of Git; separate Hugging Face model repo only if/when public release is appropriate.
- Known serious incorrect responses in EXP-003 remain. No real-world emergency/survival reliability claim or independent 48-case benchmark result is established by exporting.
