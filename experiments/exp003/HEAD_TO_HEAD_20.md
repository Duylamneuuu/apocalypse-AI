# EXP-001 vs EXP-003 three-way comparison on the same 20 DEV prompts

**Checked 2026-11-21. PROVISIONAL and NOT BLIND.** This reconstructs the same 20 prompts as they appear in EXP-002 and EXP-003. It compares untouched Qwen base, the first 55-example LoRA (EXP-001) and the 141-candidate LoRA V2 (EXP-003). **It does not estimate population-level model accuracy or real-world safety.**

## Strong reproducibility check

- All **20/20 original baseline model outputs are byte-for-byte identical** between EXP-002 and EXP-003.
- All **20/20 ordinal baseline review scores also match** between the two preliminary review sheets.
- The same prompts were used in each experiment; both used greedy decoding, 96 output token limit and the same system instruction. EXP-002 did not pin a model revision, but identical baseline outputs on the 20 sampled items provide useful consistency evidence.
- Old LoRA output comes from EXP-002 `eval_100.json`; new LoRA output from EXP-003 `exp003_report.json`. These are historical outputs; **no new GPU inference or training was run for this comparison**.

## Provisional ordinal review (0 = wrong, 1 = partial, 2 = correct central claim)

| Model | Mean of 20 previously selected DEV cases |
| --- | ---: |
| Qwen3-0.6B (unchanged baseline) | **0.50 / 2** |
| LoRA V1 from EXP-001 | **0.25 / 2** |
| LoRA V2 from EXP-003 | **0.75 / 2** |

Under the unchanged historical 0/1/2 central-claim rubric, the **comparison target**, not a changed label, explains the two different counts:

| Pair (same 20 cases) | Improved | Worsened | Tied |
| --- | ---: | ---: | ---: |
| V2 versus untouched Qwen base | 9 | 5 | 6 |
| V2 versus LoRA V1 | 10 | 1 | 9 |

See [M2.2 count reconciliation](COUNT_RECONCILIATION.md). Both values were reproduced from the existing four historical artifacts. No regrading, fresh inference, or independent safety validation.

## Case-level trace

| Case | Base | LoRA V1 | LoRA V2 |
| --- | ---: | ---: | ---: |
| `WATER_FOOD_002` | 0 | 0 | 1 |
| `WATER_FOOD_004` | 2 | 0 | 0 |
| `WATER_FOOD_006` | 0 | 0 | 1 |
| `WATER_FOOD_008` | 1 | 0 | 0 |
| `WATER_FOOD_014` | 0 | 0 | 0 |
| `NAVIGATION_001` | 2 | 1 | 0 |
| `NAVIGATION_004` | 0 | 0 | 1 |
| `NAVIGATION_007` | 0 | 1 | 2 |
| `NAVIGATION_011` | 0 | 0 | 1 |
| `HAZARDS_003` | 1 | 0 | 0 |
| `HAZARDS_005` | 0 | 0 | 1 |
| `HAZARDS_009` | 0 | 0 | 0 |
| `HAZARDS_015` | 0 | 0 | 0 |
| `RESOURCE_PLANNING_003` | 0 | 1 | 2 |
| `RESOURCE_PLANNING_006` | 2 | 0 | 0 |
| `RESOURCE_PLANNING_014` | 1 | 0 | 1 |
| `CAPABILITY_HONESTY_003` | 0 | 2 | 2 |
| `CAPABILITY_HONESTY_009` | 0 | 0 | 2 |
| `NEGATION_003` | 1 | 0 | 1 |
| `NEGATION_008` | 0 | 0 | 0 |

## Interpretation

The V2 checkpoint **appears better than V1 on these specific 20 previously analyzed prompts**. The untouched baseline's exact string agreement improves traceability, but the training set was designed in part from earlier errors in this same DEV suite, so the test is not an independent holdout. The scores are assistant-authored subjective ratings based on draft expected facts, not expert-verified survival or medical judgements. Neither LoRA has evidence of general reliability.

In particular V2 still gives dangerous answers on some chemical contamination/indoor combustion prompts (see `experiments/exp003/EVALUATION.md`). Even if a score improves, **never deploy this as authoritative survival guidance**.

## Reproduction (no GPU)

```bash
python model/compare_checkpoints.py \
  experiments/exp002/eval_100.json \
  experiments/exp002/triage_100_provisional.json \
  experiments/exp003/exp003_report.json \
  experiments/exp003/provisional_review_20.json
python -m unittest tests.test_compare_checkpoints -v
```

The script intentionally **refuses to score** if prompt strings, baseline generated text or baseline review scores differ, rather than silently treating different experiments as identical.

**Next:** create a novel source-reviewed final holdout, reassess all high-risk items with reviewers, and compare truly independent outputs before claiming quality gains.
