---
language:
- vi
- en
base_model: Qwen/Qwen3-0.6B
base_model_relation: adapter
library_name: peft
license: apache-2.0
tags:
- research
- experimental
- offline
- vietnamese
- lora
---

# AI Tận Thế 0.6B (DRAFT — NOT A PUBLISHED MODEL)

**This is an unpublished, experimental model-card draft. Do NOT upload publicly without confirming the precise base-model revision, dataset rights and final model measurements.**

## What is it?

A Vietnamese-oriented research fine-tune / PEFT LoRA adapter on **Qwen3-0.6B** for hypothetical resource-limited/offline questions. The work is done by an independent Vietnamese hobbyist project; **the original foundation model remains Qwen's work**.

## Intended uses

Offline experimentation, learning LoRA training, comparing compact language-model responses and researching Android-device performance. The separately planned Android app may combine this model with an optional offline reference library.

## Known limitations

- The initial EXP-001 adapter was fine-tuned on 55 synthetic, unreviewed examples.
- EXP-002 found serious factual/safety failures, including incorrect claims about floodwater, seawater and carbon monoxide risks.
- **Not fit for real rescue, medical, water/food safety or hazardous decisions.** False confidence and hallucinations are possible.
- No validated Android inference benchmark, no zero-error guarantee, no public quality rating yet.

## Training summary

- Base model: `Qwen/Qwen3-0.6B` (pin revision before publication).
- EXP-001 LoRA: `r=8`, alpha `16`, q/k/v/o attention projections.
- Initial training data: 55 prototype Vietnamese Q&A, **not externally audited**.
- Experimental training/evaluation histories: `experiments/exp001/`, `experiments/exp002/`.

## Evaluation (preliminary; not ready for release)

EXP-002 generated 200 total responses: 100 base and 100 LoRA. All questions were answered, but this is not 100% accuracy. Critical unsafe answer examples are documented in `experiments/exp002/EVALUATION.md`; full per-case grading and source validation remain pending.

## License / attribution — requires release review

Upstream Qwen3-0.6B lists **Apache-2.0**, see https://huggingface.co/Qwen/Qwen3-0.6B . Preserve upstream license, attribution and notices. Select an accurate license for the project's own contributions; audit third-party data and documentation rights. This draft's `license` field must be re-verified for the exact artifacts when publishing.

## Model files

Not attached here. The current LoRA weights are stored privately in the project's S3 artifact archive; keep binary weights out of Git history. A Hugging Face model repository will be created when the experiment is ready to share.


## Additional checkpoint — EXP-003 (2026-11-21)

- Continued with the same upstream **Qwen3-0.6B** base; exact experiment base revision `c1899de289a04d12100db370d81485cdf75e47ca`.
- Experimental LoRA V2 trained on 116 candidate Vietnamese pairs (25 validation). Training run `Completed` on SageMaker T4 with 445 billable seconds; private adapter + tokenizer artifact exists in S3. No Hugging Face release yet.
- Source and research results: [EXP-003 evaluation](../experiments/exp003/EVALUATION.md), [original output report](../experiments/exp003/exp003_report.json), [20-case review](../experiments/exp003/provisional_review_20.json).
- A selected, **previously analyzed** 20-prompt development probe saw mixed changes (V2 versus untouched base: 9 improved, 5 worsened, 6 comparable under provisional scoring; V2 versus earlier V1: 10/1/9 on the same historical cases, see [M2.2](../experiments/exp003/COUNT_RECONCILIATION.md)). This **cannot** be advertised as general benchmark improvement. Critical hazardous factual errors still occur, notably candle/fire and contaminated water/CO.
- Dataset is not independently reviewed and model remains **research-only, unreleased**. Further work needs diverse source-checked data, a truly blind evaluation and license audit before publishing model weights.

## Exported research GGUF — 2026-11-21 update

EXP-004 successfully merged the EXP-003 PEFT adapter into the pinned Qwen3-0.6B base and quantized a Q4_K_M GGUF. Binary `lastsignal-v2-q4_k_m.gguf`: 396,704,608 bytes, SHA256 `29e7b53c8385e11f11d51b18980a5574628291859c5b41c7a9ababeff9f9a353`, held **privately in S3** as part of `model.tar.gz`. A local llama-cli smoke test passed on AWS. It has **not** been uploaded to Hugging Face, tested on an Android phone or certified as accurate. See `experiments/exp004/RESULTS.md` and `model/EXP004_CHECKPOINT.md`. This model card remains a draft.
