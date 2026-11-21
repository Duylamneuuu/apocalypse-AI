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
