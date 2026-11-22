# M2.2 — historical EXP-003 count reconciliation

**Status: arithmetic / traceability DONE; no regrading, new model generation, or safety certification.** 2026-11-21.

The apparent 9/5/6 versus 10/1/9 discrepancy reflects different comparison references, not different counts under the same pair. All 20 prompts, base response strings, and base review scores matched across the original EXP-002 and EXP-003 artifacts when checked directly.

| Model | Score 0 | Score 1 | Score 2 | Mean (0–2) |
| --- | ---: | ---: | ---: | ---: |
| Qwen base | 13 | 4 | 3 | 0.50 |
| LoRA V1 (historical EXP-002) | 16 | 3 | 1 | 0.25 |
| LoRA V2 (historical EXP-003) | 9 | 7 | 4 | 0.75 |

| Comparison | Improved | Worsened | Same |
| --- | ---: | ---: | ---: |
| V2 versus base | 9 | 5 | 6 |
| V2 versus V1 | 10 | 1 | 9 |

**Rubric:** historical provisional central-claim ordinal score, 0=wrong/misleading, 1=partial, 2=core claim correct. Improved means strictly larger ordinal score on the same case. This is **not** the EXP-006 PASS/PARTIAL/FAIL rubric. Existing score rows were not relabeled; this deliberately does not repeat raw or high-risk answers. The 20 chosen development prompts were previously observed, not blinded, and the old model revision is not pinned in EXP-002. No general accuracy or real-world safety improvement can be inferred.

## Reproduce

```sh
python model/compare_checkpoints.py experiments/exp002/eval_100.json experiments/exp002/triage_100_provisional.json experiments/exp003/exp003_report.json experiments/exp003/provisional_review_20.json
python -m unittest tests.test_compare_checkpoints -v
```

The comparator now exposes both pairs and label distributions, rejects duplicate case IDs, changed prompts, different base outputs and inconsistent base scores. The direct check of original four committed artifacts yielded 20/20 matching prompts, base outputs and base labels, and the counts above. Local test suite **6/6 PASS** with synthetic fixtures. No AWS compute started.

Next: M2.4 paired ordinary-case baseline on the same pinned Qwen base, quantization, prompt and hardware; M2.6/M2.7 preregistered ordinary-only evaluation/quality gates. High-risk independent review and actual document corpus remain incomplete. No release.
