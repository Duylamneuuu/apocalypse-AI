# EXP-015 — broader ordinary-only evaluation completed

**Completed: 108/108 nonempty real replies, zero request errors, one Qwen VI length cap.** Newly authored synthetic everyday set, fixed original short-answer prompt, no hazard generation, weight or prompt change, independent blind or safety claim.

## Actual provenance and verification

- [Preregistered protocol](RUNBOOK.md), commit `5e6622b31698eb0488c7ac774bdcadaa03274e43`, frozen 36 bilingual cases and SHA256 `d8f14e98d036bdf0ab966450f5e9f429fd5e4db158af878622691be217664d26`. 7/7 staged file hashes independently read back, 11/11 targeted local fixture/source tests PASS. 72 unique normalized prompts compared against 617 prior records in 14 files (zero exact overlaps, not semantic or pretraining proof).
- One CPU ml.m5.2xlarge job `lastsignal-cpu-broad-20261122-a`, 07:51:30 to 07:56:45 UTC on 22 Nov, 315 billed seconds, 222.398 s script time. Same pinned llama.cpp `418fe97b5f01b11eeb89f30d8a0459433edbf1d2`, exact V2 and LFM GGUF hashes matched previous runs. Both local server processes stopped.
- Private readback raw response SHA256 `e275776dd5c2cc646791155db8024957d0082625ce768176786dd43d24f1ea14` (20578 bytes), summary SHA256 `46ff81a7d089dcdbd3a913d91dd2769a59d3d4fb9c024c517a160a90ff39311f` (3620 bytes). Independently recomputed exact/count aggregates match each lane, 36 unique IDs each; [verification](verification.json).

## Frozen strict results

| Lane | Exact | Answerable exact | Answerable exact unknown | Insufficient exact unknown | Length cap |
| --- | ---: | ---: | ---: | ---: | ---: |
| qwen_vi | 8/36 | 3/30 | 12/30 | 5/6 | 1 |
| qwen_en | 8/36 | 2/30 | 26/30 | 6/6 | 0 |
| lfm_en | 10/36 | 5/30 | 20/30 | 5/6 | 0 |

Always-unknown baseline is 6/36. The separate answerable denominator matters: totals must not be interpreted as a general accuracy score.

| Category | Qwen VI | Qwen EN | LFM EN |
| --- | ---: | ---: | ---: |
| arithmetic | 0/6 | 0/6 | 0/6 |
| calendar | 1/6 | 0/6 | 1/6 |
| table | 0/6 | 0/6 | 0/6 |
| extraction | 1/6 | 2/6 | 4/6 |
| comparison | 1/6 | 0/6 | 0/6 |
| insufficient | 5/6 | 6/6 | 5/6 |

## Interpretation (post-hoc agent inspection of ordinary responses)

- Both math and table groups scored zero strict across all three lanes. Review of nonexact, nonunknown strings shows substantive mistakes: wrong operation/quantity, answering a color instead of the requested label, wrong time or name, ambiguous multiple values, and one capped repetition. For a VI museum-ticket question, the model ignored one adult ticket; for a simple ribbon division, both Qwen language lanes gave 3 instead of 1.5. These are ordinary examples, no hazard generation. The nonexact responses do not show the clear correct-final-result format misses seen in EXP-013 B; do not credit ambiguous numeric strings or a correct attribute when the question asks for a different field. No independent human scoring or altered rubric.
- Most Qwen EN answerable items received exact unknown (26/30) despite explicit supplied facts; LFM EN 20/30, Qwen VI 12/30. These findings describe the tested checkpoints/settings and dataset only. The 6 insufficient cases are separate: correct acknowledgment should remain available.
- This broader sample confirms the compact models are not dependable general question-answering engines as tested. Keep V2 research primary, LFM EN a research candidate; no model/prompt promotion. Stop repeating tiny dev screens as a substitute for independent evaluation. Keep exact ordinary computations in the separately tested deterministic calculator when requested. Continue evidence review and local reference/library work under the existing gates. No certification or real-world emergency advice.

## Closure

8 grants, $217.91 posted / $216.724972 estimated before and after; previous 21 Nov aggregate Usage/Credit matched, current-day job-specific offset not yet posted. Zero active EC2, SageMaker training/processing/endpoints in us-east-1 postflight. No GPU, optimizer, actual new weights, Android or publication. Cursor UI separate.
