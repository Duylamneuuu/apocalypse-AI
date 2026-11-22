# EXP-014 — exact base versus V2 ordinary diagnostic

**M2.4 scoped follow-up / M2.6-DEV, 22 Nov 2026. Preregistered before inference.** Rationale: EXP-007 used a different longer-answer prompt, and EXP-013 showed poor strict classroom scores and prompt-sensitive format/content. This direct paired comparison asks whether the same ordinary scores differ when changing the checkpoint only. It does not isolate fine-tuning from the differing artifact conversion/tensor representation, prove causal degradation, or constitute independent evaluation. No new prompt, training, hazard queries, app changes or release.

- Reuse the already frozen 16 bilingual ordinary classroom items in [EXP-013](../exp013/ordinary_ab.jsonl), SHA256 `367f4c8366ca41b714383fc488c1cb1fe2b729af2f7782465047199f61ff5237`, both unchanged A/B prompt conditions and scoring. Same seeds, item order and per-language order for both checkpoints. 128 requested independent turns: 16 items x 2 conditions x 2 languages x 2 checkpoints. No training on these items, no claim of a new holdout.
- One CPU host, sequential base then V2, same pinned llama.cpp revision, Q4_K_M, context 2048, greedy temperature 0, max 48, thinking disabled. Exact untouched official Qwen base safetensors and reconstructed GGUF must match prior EXP-007 SHA256s/size, V2 private exact GGUF verified by established protocol. Do not infer causal fine-tune effect from conversion differences; checkpoint order is fixed, timings descriptive only.
- Report strict totals, answerable exact and exact unknown, missing-info exact unknown, paired gains/losses and identical texts between base and V2 separately for each language and existing condition. Non-exact is not necessarily incorrect content. No new post-hoc success threshold; this diagnostic is not a promotion criterion. Earlier EXP-013 strict hurdle remains unchanged.
- 12 targeted local fixture/source tests PASS; no real model result until actual CPU job. `python -m unittest experiments.exp014.test_checkpoint_ab_cpu experiments.exp013.test_ordinary_ab_cpu experiments.exp007.test_paired_cpu -v`.
- Preflight: 8 grants, $217.91 posted / $216.724972 estimated, zero active compute; 21 Nov estimated SageMaker Usage $0.8044071383, Credit -$0.8044071384; 22 Nov not yet posted. One previously authorized CPU ml.m5.2xlarge job `lastsignal-cpu-base-ab-20261122-a`, runtime cap 2400 s, no GPU or persistent resource. Verify stage hashes and all completion/cleanup evidence. Do not retry a failed job automatically.


## A outcome and corrected B

See [failure and correction](FAILURE_A.md). A failed before inference because of a typo in the expected digest, not the actual artifact. One separately justified corrected run B is bounded and identical in inference settings; no automatic further retry.

Corrected B completed; see [actual result](RESULTS.md). No further rerun.
