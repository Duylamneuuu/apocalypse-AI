# Sudden-onset scenario drafts — 2026-11-23

144 Vietnamese situation drafts for the moment ordinary life stops: the power, water, phone signal, road, or market is suddenly gone and the person does not know the first move. The tone is that sudden-collapse feeling. These are realistic household and neighborhood situations, not film scripts, supernatural rules, or copied dialogue.

`sudden_onset.jsonl` is a **draft scenario bank**.

- `training_ready` is false. Do not merge these rows into `data/sft-v2/candidates.jsonl` or a training job.
- Questions were checked so they do not exactly match the V1 holdout, the 48-case post-training set, the original 55 training prompts, or the 141 SFT-v2 candidates. That check is textual, not a full semantic-leak audit.
- Answers are cautious drafts. They are **not** certified medical or emergency advice, and they are not a substitute for local official instructions.
- A `source_url` points at an official page used as background. It does not mean a reviewer approved the Vietnamese wording.
- High-risk answers deliberately avoid invented bleach doses, “boil floodwater or seawater and drink it,” indoor generators, and medicine doses.

Run:

```bash
python -m unittest knowledge.sources.test_validate_candidates -v
```
