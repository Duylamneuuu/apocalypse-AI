# Ordinary bilingual SFT research preparation — diversity supplement

**2026-11-22 owner direction:** continue the existing Vietnamese/English path. Do not switch to English-only, add a translation architecture, change the current models, or launch training. These are isolated, synthetic everyday educational examples only; do not combine them with operational survival material or integrate them into the product. V1 is frozen unchanged.

## New examples

30 individually drafted scenarios, each with its own question and answer in both languages (60 rows). No template multiplication. Examples cover reading short notices, format compliance, school arithmetic, polite rewriting, summarization, non-operational language switching, genuinely missing details and multi-turn context. Two scenarios explicitly request a different answer language; this is not evidence of standalone translation quality. All examples use invented low-stakes facts; no external text was imported. This is not human-authored or independently reviewed data.

| Category | New train candidates | New validation candidates |
|---|---:|---:|
| Reading | 8 | 2 |
| Format | 8 | 2 |
| Calculation | 8 | 2 |
| Language | 8 | 2 |
| Missing facts | 8 | 2 |
| Dialogue | 8 | 2 |
| Total | 48 | 12 |

Inventory across v1 and supplement: 400 rows, 200 underlying scenarios, 200 VI/200 EN prompts; 318 train and 82 development validation candidates. These counts do not mean there are 400 independent concepts. Validation is developer-visible, not a new blind set, and no training-ready export of the combination is produced.

## Checks and review

```sh
python data/ordinary-sft-prep-v1/validate_dataset.py
python data/ordinary-sft-prep-v2/build_candidate.py --check
python data/ordinary-sft-prep-v2/test_review.py
python data/ordinary-sft-prep-v2/verify_review.py data/ordinary-sft-prep-v2/review_queue.csv
```

The source and generated JSONL/checksum manifest are reproducible. V1 file hashes are verified; 60 new rows have structure checks, including 22 objectively checked answers, and 70 unique new user turns have zero normalized exact overlap with v1 or 787 historic prompt strings from 653 records across 15 files (see `leakage_report.json`). No semantic or blind-review claim. Short-form exact references do not ensure naturalness or equivalent translations. Independent review remains pending for all 400 rows.

`review_queue.csv` is a human-readable **blank assignment**, containing every candidate's conversation, answer, provenance, language, split, ID and content digest. Work on a copy, not the frozen sheet. Reviewers should fill only `reviewer_id`, `correctness`, `naturalness`, `format`, `ambiguity`, `verdict`, `notes`. Each dimension is `PASS`, `FAIL`, or `UNSURE`:

- Correctness: all relevant supplied details are accurately represented; no unsupported inference or calculation error.
- Naturalness: idiomatic in the requested language; accents and names preserved as appropriate. A bilingual reviewer should compare paired content and flag mismatched meaning. Multiple valid translations exist.
- Format: follow the requested answer language, length, structure and exact strings, rather than rewarding only a single response wording on open-ended tasks.
- Ambiguity: instructions and facts determine the reference, or the question intentionally lacks a specific detail that the answer identifies.
- Verdict: `accept` only if all four pass, otherwise `revise` or `reject` with a specific reason. A different reviewer should independently sample each category/family. Record identity/independence outside this automated file checker; it cannot establish expertise or review provenance.

The review checker refuses altered candidate content, missing/duplicate IDs, invalid verdicts and accepted rows with unresolved flags. It cannot approve training or validate reviewer independence. `PASS` tests include a fake one-row review fixture only; the actual review queue is blank. Revisions must receive a new version/digest and review, not quietly edit old rows.

## Remaining gates

- Full independent bilingual review and a fresh sealed ordinary evaluation (not drawn from these scenario families). Older development evaluations remain development-informed.
- Actual tokenizer/message-rendering and supervision audit on the intended pinned tokenizer. Current local environment lacks transformers, tokenizers, Jinja2 and torch; no actual tokenizer or model was run. Do not mislabel structural checks as that preflight.
- No paid compute, model change, new runner, integration, public release, or Android work. Existing M2/M3 gates remain HOLD; the app and source-library priority remains unchanged.
