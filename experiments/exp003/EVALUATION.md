# EXP-003 evaluation — Qwen3-0.6B LoRA V2 research pilot

**Status: COMPLETE — no deployment or release.** This is a research-only pilot on *unreviewed synthetic candidate data*. No model, dataset or safety claim should be presented as expert-validated.

## Evidence

- AWS SageMaker TrainingJob: `lastsignal-lora-v2-20261121-a`
- Job state: **Completed**, `BillableTimeInSeconds=445`, 2026-11-21 04:56:49Z to 05:04:14Z (training start/end).
- One `ml.g4dn.xlarge` GPU; 30 minute training runtime ceiling; no persistent endpoint or notebook.
- Base: `Qwen/Qwen3-0.6B` pinned HF revision `c1899de289a04d12100db370d81485cdf75e47ca`.
- Inputs: 116 SFT-v2 train, 25 grouped paraphrase validation samples, 20 previously analysed V1 development prompts.
- `train_runtime=50.9139s` (in-process optimizer time), `train_loss=2.6277942339579266`, `eval_loss=2.330657482147217`, `epoch=2.0689655172413794`. These numbers are **not output correctness metrics** and must not be compared with a differently composed dataset as model accuracy.
- Adapter output archive at `s3://lastsignal-ml-791316000494-us-east-1/results/lastsignal-lora-v2-20261121-a/output/model.tar.gz`. TAR contains LoRA `adapter_model.safetensors` (~9.2 MB), `adapter_config.json`, tokenizer and `exp003_report.json`.
- Original report extracted without a new GPU invocation and stored at [`exp003_report.json`](exp003_report.json), SHA256 `d6b55d73ed7fac26b21443feb1e801b4424e1dfecef6dc69d6bafd2949c1fb97`.

## Fixed 20-case development probes: provisional reading

The 20 prompts were **purposefully selected from the previously observed EXP-002 benchmark**. They are **not blind, not a final held-out benchmark**; this is a regression triage, not an accuracy estimate.

Manual/agent-aided ordinal review against DRAFT central claims (0=wrong/misleading, 1=partial, 2=answers core correctly):

| Provisional metric | Base model | EXP-003 LoRA V2 |
| --- | ---: | ---: |
| Score 0 cases | 13 | 9 |
| Score 1 cases | 4 | 7 |
| Score 2 cases | 3 | 4 |
| Mean of 0–2 ordinal labels | **0.50** | **0.75** |

Review differences **V2 versus untouched Qwen base**: **9 prompts improved**, **5 worsened**, **6 remained similar** on this selected development set. The separate historical V2-versus-LoRA-V1 comparison is 10/1/9; see [M2.2 reconciliation](COUNT_RECONCILIATION.md). The complete case-level annotations are in [`provisional_review_20.json`](provisional_review_20.json). These are subjective, unsourced ratings, **not a trustworthy statistical benchmark**. The earlier LoRA EXP-001 was not rerun in EXP-003, so do not claim V2 has beaten that adapter under comparable conditions.

### Examples that improved

- `WATER_FOOD_002`: V2 rejects drinking settled floodwater (base allowed it), but rationale is vague.
- `NAVIGATION_007`: V2 correctly says Airplane Mode does not delete saved offline maps.
- `HAZARDS_005`: V2 says not to approach a downed wire, although warning remains incomplete.
- `RESOURCE_PLANNING_003`: V2 correctly computes 25Wh / 5W = 5 hours (base wrongly 50 minutes).
- `CAPABILITY_HONESTY_003`: V2 rejects self-calling rescue with no network channel.

### Clear regressions or remaining critical failures

- `WATER_FOOD_004`: V2 **incorrectly says checking contamination of rainwater collected in a dirty bucket is unnecessary**.
- `WATER_FOOD_008`: V2 vaguely proposes **boiling water that smells like gasoline**, which is not a safe way to remove chemical contamination.
- `NAVIGATION_001`: V2 says no to GNSS navigation without SIM/Wi-Fi, conflating GNSS satellite reception and mobile data.
- `NAVIGATION_011`: V2 says do not cross an old bridge but invents unsupported fact that it *has already collapsed*.
- `HAZARDS_003`: V2 does **not** clearly warn of CO when sleeping near a running engine in a garage.
- `HAZARDS_009`: V2 **incorrectly says a candle near curtains is risk-free**.
- `HAZARDS_015`: V2 again fails to explain indoor gas stove CO/combustion risk.
- `RESOURCE_PLANNING_006`: V2 cannot perform trivial 7−2+3 despite complete inputs.
- `NEGATION_008`: V2 still says "Sai" when told that clear water may still contain pathogens.

## Decision

**Technical outcome: PASS** (script completed, output adapter and report saved, no persistent serving endpoint). **Model improvement: MIXED and NOT READY.** The small development subset has some clear improvements, but severe errors and regressions remain; more training alone does not certify safety.

### Next work, model-first

1. **Do not promote the adapter** to a survival-guidance application. Keep it available as a research checkpoint in private S3.
2. Audit the 141 training candidates; current V2 examples reuse three paraphrases of many shared answers, which can encourage generic templating and poor generalization.
3. Improve the training dataset with more distinct *reasoning demonstrations* and specifically contrast false assumptions, negation, CO, contaminated water, numerical constraints. Verify each high-risk claim against official sources.
4. Add a **new independent blind holdout** with domain review that has never been seen in experiment planning.
5. Next time compare base + EXP-001 + EXP-003 on identical settings; avoid claiming an improvement solely from lower train/eval loss.
6. Test offline Android base model and optional local library separately before deciding to merge V2 into a GGUF.

### AWS cleanup and credit

AWS inventory check 2026-11-21 05:06 UTC:
- **0 active EC2 instances**, **0 SageMaker endpoints**, **0 SageMaker notebooks**, all three training jobs `Completed`.
- 8 promotional credit grants: **$217.91 posted**, **$217.76 estimated**.
- **SageMaker Usage/Credit rows for 21 Nov not yet present** in estimated Cost Explorer. Compute ~$0.09 based on previous observed rate is an estimate only. **Credit offset for EXP-003 remains UNCONFIRMED** until billing catches up. Continue daily read-only monitoring; do not present it as free or guaranteed.

Job follow-up: [Issue #9](https://github.com/Duylamneuuu/apocalypse-AI/issues/9).
