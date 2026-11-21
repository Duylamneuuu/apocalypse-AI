# SFT-v2 candidate dataset — 2026-11-21

- **141 candidate examples**, Vietnamese, Qwen3-0.6B model-first experiment.
- `candidates.jsonl` is a **draft**. It must not be called expert-validated training data.
- 72 cases have authoritative topic-reference URLs (EPA/CDC/FDA/CPSC/Google Maps). URL presence does **not** prove each example's wording was expertly checked.
- 39 model-behavior / negation examples have no third-party source and require reasoning review.
- 30 arithmetic examples have programmatically checked answers.
- No normalized exact overlap with original 55 training questions or the 100-case V1 development benchmark. This does not establish semantic independence.

## Review and provenance

Fields: `id`, `topic`, `question`, `answer`, `source_url`, `review_status`, `split`.

Status `agent_source_topic_checked_needs_independent_review` means official source context supports the general topic but no expert has approved each individual answer. `agent_authored_logic_needs_review` means human validation needed. `arithmetic_programmatically_checked` is a structural check only.

Run:

```bash
python tools/validate_sft_v2.py data/sft-v2/candidates.jsonl --benchmark benchmarks/v1/holdout_100.jsonl --old-train data/prototype-v1/train.jsonl
```

## Training caution

The V1 benchmark has now been examined in detail to choose failure categories, so it is a **development benchmark**, not a truly untouched final holdout. Create a new independent blind evaluation before public performance claims. Train only on source-reviewed examples; preserve grouped paraphrases when generating train/val splits to reduce leakage. Keep model as Qwen3-0.6B unless measured Android constraints justify a change.

This dataset is experimental and not a set of emergency instructions. Credible references: https://www.epa.gov/ground-water-and-drinking-water/emergency-disinfection-drinking-water, https://www.cdc.gov/water-emergency/about/, https://www.fda.gov/food/buy-store-serve-safe-food/food-and-water-safety-during-power-outages-and-floods, https://www.cdc.gov/natural-disasters/psa-toolkit/avoiding-carbon-monoxide-poisoning.html, https://www.cdc.gov/natural-disasters/response/what-to-do-protect-yourself-from-electrical-hazards.html, https://support.google.com/maps/answer/6291838/.
