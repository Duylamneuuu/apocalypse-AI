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

## Real offline GGUF evaluation, after export

Start a `llama-server` on the test device with the Q4_K_M checkpoint, bound to localhost. The bridge does not need cloud access. From the repo root:

```sh
python benchmarks/v2/run_local.py --model lastsignal-qwen3-0.6b \
  --benchmark benchmarks/v2/posttraining_48.jsonl \
  --output /tmp/lastsignal-v2-run.json
```

This sends all 48 prompts sequentially to **127.0.0.1:8080** and archives raw outputs/timing. It does **not** automatically score correctness. Review each risky response and report limitations.

**The benchmark runner is authored source code, not evidence a physical Android device or GGUF model has been tested yet.**
