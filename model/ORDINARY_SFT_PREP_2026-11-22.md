# Ordinary model research preparation — 2026-11-22

**Owner request:** prepare data and research the fine-tuning approach carefully before doing a new run. **Status: preparation only.** No new GPU/CPU model job, no model or adapter training, no product integration, no public publication. The educational-language study is isolated from the existing survival model and its corpus.

## What the previous experiments actually establish

| Evidence | Observed result | Limit |
|---|---|---|
| EXP-014 | original 34/64, V2 36/64 strict; VI A/B tied 9/16 | narrow internal development comparison, not a causal attribution |
| EXP-015 | V2 VI 8/36; V2 EN 8/36; Lite EN 10/36 | development-informed; do not promote a model based on this screen |
| EXP-015 answerable-only | 3/30, 2/30, 5/30 | abstention and wrong answers both matter |
| EXP-015 math/table groups | 0/6 strict in each group for all three runs | current standalone answers are unreliable even for low-stakes tasks |

## V2 data and processing audit (historical, no reuse)

At PR #28 head `3a5f6d44ca96f5d39074141782eb1e610a3f670e`, EXP-003 contains 116 training and 25 validation rows, all Vietnamese. The training data includes 56 groups, validation 11 groups, with no group-ID overlap. Only 26 train/4 validation rows have arithmetic labels checked programmatically; the other review labels call for independent review. Training response median is 155 characters, validation 175. 54/116 train responses begin with `Không` (18/25 validation); the heuristic count of explicitly insufficient-information phrases is 3/116 train, 0/25 validation. Negative answers can be correct: these counts do not prove that the resulting model learned an invalid tendency to abstain. Review status is not expert approval.

The historical run reports 60 optimizer steps (about 2.07 epochs), evaluation loss about 2.33. Loss is not an answer-accuracy score. The older recipe manually built prefix and answer token IDs separately and appended EOS; length limiting/skipping was not accompanied by explicit per-example supervision audit. It used a fixed Vietnamese conversational prompt, whereas subsequent developer screens often insisted on terse exact answers and used deterministic non-thinking inference. These differences are possible confounds, not established root causes. Increasing training duration or number of variations alone is not a logically justified fix.

## Primary-source implementation research

- [Hugging Face chat templating](https://huggingface.co/docs/transformers/chat_templating): use the model chat template consistently; distinguish training formatting from the inference generation prompt and avoid duplicated special tokens.
- [TRL 0.21 SFTTrainer documentation](https://huggingface.co/docs/trl/v0.21.0/en/sft_trainer): assistant-only supervision depends on template support for assistant generation spans. The exact installed version/template must be inspected; neither generic trainer flags nor manual prefix lengths alone prove a correct label mask.
- [Official Qwen3-0.6B model card](https://huggingface.co/Qwen/Qwen3-0.6B): the reference checkpoint is already pretrained/post-trained and supports thinking/non-thinking modes. Its recommended use is not identical to the deterministic decoding protocol used for controlled internal measurements. Keep ordinary conversational quality and controlled exact-format evaluation distinct, and predeclare decoding before comparison.

## Prepared evidence and remaining gates

1. A new, isolated low-stakes educational dataset: [ordinary-sft-prep-v1](../data/ordinary-sft-prep-v1/README.md), 270 train + 70 family-disjoint validation rows, paired VI/EN, deterministic original scenarios. Automated checks passed all 340 reference/structure checks; 0 normalized whole-string matches against 653 historical rows (15 files). It is not a broad external factual corpus and has not undergone independent human review.
2. Independent bilingual review must be complete before any consideration of using these rows. Expand diversity with independently authored ordinary examples rather than multiplying templates. Keep a separate independent blind set with unseen families, frozen scoring and separate correctness, abstention, language, instruction-following and format measures; old EXP-012/013/015 are development-informed.
3. Tokenizer/runtime preflight remains unexecuted: this environment lacks the actual model tokenizer/ML stack. Inspect the actual full-message rendering and supervision masks; demonstrate no duplicated special tokens, silently truncated records or empty targets. Check the native chat behavior on ordinary cases separately. Do not infer readiness from schema validation.
4. No training or compute launch authorized by this handoff; no training code or weights included. Preserve V2 and Lite as existing research artifacts. New findings do not justify changing the app, routing, existing models, independent review/release gates, or Android priority.

This is deliberately a preparation checkpoint, not a claim of improvement or a production recipe.
