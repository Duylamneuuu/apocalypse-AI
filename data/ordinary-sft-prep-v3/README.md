# Ordinary bilingual candidate expansion — batch 3

**Prepared, not trained (2026-11-22).** Owner asked to build more data while retaining Vietnamese and English. This is a standalone ordinary educational candidate corpus only. It is not a survival-knowledge expansion or a product training set; no merge into an operational model, deployment, or launch is authorized. Earlier v1/v2 bytes remain frozen.

Batch 3 contains 100 individually drafted fictional everyday scenarios, each with its own Vietnamese and English rendition (200 rows). No automatic template multiplication, copied public material or real personal records. Most situations concern classroom tasks, library notices, hobbies, schedules, small purchases, or wording. The two renditions are related rather than independent concepts. Every record remains pending independent review.

| Category | New train candidates | New development validation candidates |
|---|---:|---:|
| Arithmetic | 16 | 4 |
| Table lookup | 16 | 4 |
| Calendar and time | 16 | 4 |
| Reading | 16 | 4 |
| Format compliance | 16 | 4 |
| Language | 16 | 4 |
| Missing facts | 16 | 4 |
| Comparison | 16 | 4 |
| Classification | 16 | 4 |
| Dialogue | 16 | 4 |
| **Total** | **160** | **40** |

Combined *inventory*, not a merged training export: 600 rows, 300 paired scenarios, 300 prompts in each language, 478 train and 122 developer-visible validation candidates. All scenario translations stay in one split. Similar concepts can still occur across splits and versions; a fresh independent blind holdout is still required.

## Evidence

```sh
python data/ordinary-sft-prep-v1/validate_dataset.py
python data/ordinary-sft-prep-v2/build_candidate.py --check
python data/ordinary-sft-prep-v2/test_review.py
python data/ordinary-sft-prep-v3/build_candidate.py --check
python data/ordinary-sft-prep-v3/test_candidate.py
```

- Both previous candidate versions (400 rows) match their frozen SHA256 records. The new data reproduces exactly; all 200 records pass structure checks. Structured references independently calculate or check 110 final answers; other 90 require semantic review. Even computed answers still need human review of prompt-to-reference alignment, bilingual equivalence and wording.
- 220 distinct normalized new user turns, zero exact matches with v1/v2 or 787 historical prompt strings across 653 rows/15 files (see `leakage_report.json`). A deliberately narrow same-language word-trigram Jaccard threshold of 0.75 yielded zero flags against v1/v2 and within the new set. This is not semantic deduplication, pretraining-leakage proof, or evidence of unseen skills.
- 8/8 batch tests pass, including invalid structured references, split pairing, hash reproduction, lexical-flag fixtures and blank-review checker compatibility. `review_queue.csv` covers the 200 new rows; the separate [v2 review queue](../ordinary-sft-prep-v2/review_queue.csv) covers the earlier 400. Both remain blank, so human-reviewed approvals remain zero.

## Remaining preparation

Follow the same [review rubric](../ordinary-sft-prep-v2/README.md) for this separate 200-row sheet. Reviewers should work on copies, preserve candidate digests, check bilingual meaning and distinguish exact-format from open-ended acceptable wording. A different reviewer must independently sample each group. Any changes require a new version and checksums. Do not label synthetic labels or automated checks as genuine user validation.

The fresh sealed evaluation and actual tokenizer/message-format preflight are still pending. This batch did not run a tokenizer, model, training, quantization, cloud job, deployment, or app integration; no modification to existing model weights or W1/K1 work. Public release, Android and M2/M3 training gates remain unchanged. More candidate volume by itself is not evidence that a model is ready or has improved.
