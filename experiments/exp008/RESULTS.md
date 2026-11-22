# EXP-008 / M2.4-LITE — Vietnamese ordinary-only candidate screening

**Completed; LFM2.5-350M is not acceptable as a drop-in Vietnamese replacement under this configuration.** Owner clarifies Vietnamese is preferred, not mandatory; English-first plus optional offline translation remains an alternative to test. No model switch, fine-tuning, Android or release.

- Job `Completed`, `lastsignal-cpu-lite350-20261121-a`, one ml.m5.2xlarge CPU, started 15:52:59 UTC / ended 15:58:53 UTC, 354 billed seconds. 2400s hard runtime. Both local servers stopped. Git source `fb9556a43e65b052b47d43a07acd5997544b7e55`.
- Qwen V2 exact EXP-004 GGUF: 396704608 bytes, SHA256 `29e7b53c8385e11f11d51b18980a5574628291859c5b41c7a9ababeff9f9a353`. LFM official pinned [artifact](https://huggingface.co/LiquidAI/LFM2.5-350M-GGUF/blob/bb7ee58b243e4cede04187e323e760b04f8a0091/LFM2.5-350M-Q4_K_M.gguf): 229312224 bytes, SHA256 `7e6f72643caafc9a68256686638c4d7916f2cec76d1df478d4c3ddcd95a6aed4`; **42.2% smaller weights**. Actual mobile RAM/temperature unmeasured. License [LFM1.0](https://www.liquid.ai/lfm-license), not Apache-2.0.
- Same one host/build `418fe97b5f01b11eeb89f30d8a0459433edbf1d2`, Q4_K_M, same 18 frozen ordinary prompts, output cap 180 tokens, temperature 0, context 2048, non-thinking, V2 then LFM with native chat templates; no hazard prompts/outputs. V2 18/18 text identical to EXP-007.

| Metric | Qwen V2 | LFM 350M |
| --- | ---: | ---: |
| Valid responses | 18/18 | 18/18 |
| PASS / PARTIAL / FAIL | 10 / 5 / 3 | 0 / 3 / 15 |
| Mean end-to-end response | 1.003 s | 2.142 s |
| Median response | 0.903 s | 2.171 s |
| Total completion tokens | 737 | 3179 |
| Reached 180 token cap | 0 | 16 |
| Clear Vietnamese (manual) | 13 | 0 |

[Review rationale](paired_review.json), [counts](paired_counts.json). Same provisional rubric as EXP-007; LFM 0 improved, 15 worsened, 3 tied. Vietnamese predominantly present but repeatedly semantically garbled or cut off. On two arithmetic examples it reached the correct initial numeric result but appended unsupported/incoherent claims. This is a single-agent exploratory ordinary review, not general accuracy. Differences in tokenization/answer length mean raw latency does not establish decode-speed superiority. This configuration is a strong negative result for direct Vietnamese use, not a test of the model's English capabilities.

S3 private summary SHA256 `081861434f8398be13a181a51a74d00a07bb2dce3e9551d3783eb1984f1ebca2`; private ordinary replies SHA256 `9c8988c2c0861e7ba2614273bab6fc4d1a83543f856fdba06e02e17af214cf70`. Read back 18 exact IDs each, postflight zero active compute/processing/endpoints/EC2 in scope; 8 grants $217.91 posted / $217.39 estimated. EXP-008 charge offset not confirmed. 13 scoped/local review tests PASS; [source commit CI](https://github.com/Duylamneuuu/apocalypse-AI/actions/runs/44921393223) both jobs passed (before post-run review helper). No GPU or training.

**Decision:** keep Qwen main, proceed to EXP-009 ordinary English comparison of both models to determine whether further evaluation of English-first + separate offline translation is justified. No claim the translated product works yet.
