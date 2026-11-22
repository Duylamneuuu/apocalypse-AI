# M2.6-DEV — EXP-012 abstention diagnosis

Analysis of previously generated **ordinary-only** private outputs; no new inference, training or model promotion.

## Evidence and scope

S3 GetObject for the prior EXP-012 private response object returned 20,823 bytes with SHA256 `153d4392561012c76368f2c79030d35ee40708e26fe71ca185b9fd0d3f6be028`, matching [verification](verification.json). This is the same 96-response development screen, not an independent evaluation. No raw response artifact or private account identifiers copied here.

## Finding

The original short-answer instruction explicitly permits “unknown” or “không biết” when information is insufficient. The frozen set has 8/32 missing-information cases and 24/32 answerable cases in each lane. An unconditional unknown baseline would score **8/32**, get 8/8 on missing-information and 0/24 on answerable questions under the same exact-match rubric.

| Lane | Original exact /32 | Exact unknown on answerable /24 | Exact unknown on insufficient /8 |
| --- | ---: | ---: | ---: |
| Qwen VI | 13 | 7 | 8 |
| Qwen EN | 8 | 22 | 8 |
| LFM EN | 14 | 13 | 8 |

In the Qwen English lane the remaining two answerable replies were also exact failures: total 8/32, matching the unconditional baseline's score and exact-pass set. This is evidence of **prompt-specific over-abstention**, not proof that the model cannot answer in English or that the system prompt caused it. The VI model also made both content and output-format mistakes: in the arithmetic group three answers contained the correct final result but extra text failed strict format; other errors were substantive. The preregistered exact scores and gate remain unchanged.

## Smallest informative next experiment

Before inference freeze a *new*, ordinary-only and non-overlapping development set with balanced answerable and insufficient-information examples, both Vietnamese and English. Compare two system prompts: (A) existing conditional-abstention instruction, (B) explicit instruction to answer when the supplied information suffices and say unknown only when it does not. Keep exact same model artifact, decoding, host, language, items and token cap per paired comparison; randomize prompt condition order. Include unconditional unknown as a computed no-model baseline. Do not remove legitimate abstention.

Predefine both exact format and independently reviewed answer correctness, answerable abstention rate, insufficient-info false-answer rate, raw outputs and request errors. Report each lane separately and uncertainty from the small sample; no safety or model-release conclusion. Freeze and record all prompts and acceptance criteria before running; don't train on EXP-012 or the new evaluation. If infrastructure or permissions block the run, record that instead of simulating. Qwen remains primary; LFM English can use the same frozen English set as a separate exploratory lane. A controlled result is needed before promoting any prompt change or attributing causality.

No AWS compute, GPU, translation, model weights or Android work performed in this analysis.
