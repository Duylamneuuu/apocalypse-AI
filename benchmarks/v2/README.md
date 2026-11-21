# Post-training evaluation V2 — 48 new Vietnamese scenarios

- **48 prompts across eight categories** (6 each).
- Generated **after** EXP-003 training completed, and not used by EXP-001, EXP-002 or EXP-003.
- Structural exact normalized question comparison against 55 historic train, 141 V2 candidate train and the 100-case V1 development benchmark was PASS when authored. This does **not** guarantee semantic independence from old prompts or source content.
- Each case has draft expected/forbidden factual claims and source URLs when safety-related. Sources such as US EPA/CDC, NWS, Red Cross and Google Maps help were consulted for general principles, but **individual labels have not received independent expert/source verification**.
- This dataset is **post-hoc unseen**, not a fully registered, blinded final benchmark. It is suitable for regression exploration and identifying failures, not for publishing definitive model accuracy.
- Do **not** train on this set; maintain its evaluation role for future model checkpoints. For credible public benchmarks, create a separate preregistered, independently reviewed test set.

## Structural checks

```sh
python benchmarks/v2/validate.py benchmarks/v2/posttraining_48.jsonl \
  --prior data/prototype-v1/train.jsonl data/sft-v2/candidates.jsonl benchmarks/v1/holdout_100.jsonl
```

## Real GGUF scoped evaluation — EXP-006

[Actual results](../../experiments/exp006/RESULTS.md), [preliminary label review](LABEL_REVIEW.md). Exact frozen V2 GGUF evaluated on authorized AWS CPU using the [controlled harness](../../experiments/exp006/controlled_eval.py): 18 ordinary cases generated in two lanes, 30 hazard/medical cases audited statically with **zero generation**. Do not treat these as 48 scored model answers. Preserve the frozen benchmark but do not run unreviewed operational high-risk prompts or publish hazardous raw outputs. The older general runner is historical authored code, not evidence of completed full benchmark or Android testing. 
