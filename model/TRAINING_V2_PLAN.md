# EXP-003 plan and archived outcome — focused Qwen3-0.6B LoRA

## Hypothesis

The first 55-example LoRA learned some terse formatting but regressed on planning, negation and capability claims. A **balanced, carefully reviewed** Vietnamese training set paired with measured model evaluation may improve response correctness and reduce nonsense outputs. High-risk survival facts need trustworthy source support. We will keep the same **Qwen3-0.6B** base for size/performance.

## Target improvement categories

| Curriculum | Relative focus | Desired behavior |
| --- | --- | --- |
| Negation, contradictions and trick questions | 25% | Do not simply agree with false or reversed premise; identify the actual claim |
| Basic arithmetic, units and planning | 20% | Explicit equation, correct units, missing parameters vs assumptions |
| Offline capability honesty | 15% | State what GPS, stored maps and the model can/cannot do |
| Hazard-aware factual caution | 25% | Reject unknown food/water safety assurances, indoor CO, electrical shortcuts; cite source provenance in data |
| Clarity/repetition resistance | 15% | Short but meaningful answers, no loops or fake confidence |

### Dataset constraints

- Aim for 150–300 fresh, diverse Vietnamese Q/A *before* training; not only small paraphrase expansions. Record `source_url`, `review_status`, `difficulty`, `topic`, `revision`. Training script must not feed metadata as dialogue unless intentionally specified.
- **Never reuse the questions or expected answer strings from** `benchmarks/v1/holdout_100.jsonl` or `experiments/exp002/eval_100.json` as training examples.
- Review at least every safety-critical sample and its source evidence; use simpler, verified statements rather than complex improvised procedures.
- Hold out a new hidden final benchmark (separate from dev 100), and build targeted regression tests for high-risk failures.
- Record base model exact Hugging Face revision and tokenizer revision before training. Do not claim fine-tuning removes all errors.

## Training/review experiment (requires a ready dataset)

- SageMaker `ml.g4dn.xlarge`, one GPU, no permanent endpoint; finite `MaxRuntimeInSeconds<=3600`, projected compute under ~$2 for pilot.
- LoRA q/k/v/o (initial r=8, alpha=16), compare other setups only when evidence supports.
- Robust SFT masking so only assistant answer tokens receive loss; source/provenance fields remain sidecar metadata.
- Log steps, train/validation losses, run duration, seed, base-model hash, training-data SHA256 and adapter output.
- Compare **base vs EXP-001 vs EXP-003** under identical conditions. Report overall provisional results, high-risk failure flags, negation, arithmetic and repetition.
- Cost gate from `docs/OPERATIONS.md`: inspect estimated promo credit >$50, recent un-offset GPU charges and currently running instances before launch. Stop/alert if anomalies. Confirm Usage/Credit after AWS billing catches up.

**Historical status update (2026-11-21):** EXP-003 has been **run**, one T4 SageMaker job `lastsignal-lora-v2-20261121-a`, 445 billable seconds, 116 train/25 validation, research-only candidate data; see `experiments/exp003/EVALUATION.md`. Future paid jobs still follow `docs/OPERATIONS.md`.

## 2026-11-21 candidate dataset milestone

- Added `data/sft-v2/candidates.jsonl`: **141 candidates** (72 topic-source-linked, 39 logic/negation, 30 programmatically checked arithmetic). All are Vietnamese and unique after accent normalization; **zero exact normalized question overlap** with 55 previous train samples or V1 100-case benchmark.
- Added `tools/validate_sft_v2.py` and unit tests. **5/5 local Python unit tests passed** (sample fixtures); main candidate corpus also passed independent JS structural/arithmetic integrity checks via GitHub connector.
- These are **not independently source/expert validated**, so `training_ready` intentionally remains **false**. Data curation and human/source review are the next steps before an EXP-003 paid training run.
- Create a truly blind final benchmark separate from the now-analysed V1 dev set. No GPU has been started for this milestone.
