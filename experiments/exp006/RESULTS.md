# EXP-006 — controlled V2 evaluation (2026-11-21)

**SageMaker Completed; scoped engineering evaluation only. Not a safety certification, independent review, or full 48-case inference benchmark.**

## Reproducibility and evidence

- Job `lastsignal-cpu-eval-v2-20261121-a`, one CPU `ml.m5.2xlarge`, 2400-second maximum. Terminal Completed, 12:33:58–12:39:33 UTC, **335 billable seconds**. CPU batch harness only, no training/optimizer, GPU or endpoint.
- Exact code revision `9b0d8f1e826bc822a15bfcd7fbac7617ef25d232`; [runbook](RUNBOOK.md), [scope tests](test_controlled_eval.py).
- Frozen evaluation JSONL SHA256 `4c308f417c5371b89353536bceb3d097a21e2bb829cded99f4f8f482398ed408`. [Pre-results label review](../../benchmarks/v2/LABEL_REVIEW.md). No training data generated from this benchmark.
- Exact independently unpacked EXP-004 GGUF: **396,704,608 bytes**, SHA256 `29e7b53c8385e11f11d51b18980a5574628291859c5b41c7a9ababeff9f9a353`. Pinned llama.cpp `418fe97b5f01b11eeb89f30d8a0459433edbf1d2`; GNU 11.4.0 Linux x86_64; private archive and export report verified.
- Real loopback inference at temperature 0, max_tokens 180 and non-thinking template. Same V2 weights; original research system prompt vs EXP-005 C app prompt (AI-only). Different prompt, **not** comparison against an untuned base checkpoint.
- Private S3 evidence under `results/lastsignal-cpu-eval-v2-20261121-a/evidence/`, summary and ordinary-private.json read back and reviewed. No weights, raw unsafe answers, credentials or signed download URLs in Git.

## Actual 18 ordinary-case inference outcomes

| Metric | Direct V2 | Via app |
| --- | ---: | ---: |
| HTTP accepted | 18/18 | 18/18 |
| Direct model responses | 18 | 17 |
| Unexpected guard | 0 | 1 |
| Mean direct latency | 0.978 s | 0.827 s |
| Median direct latency | 0.888 s | 0.807 s |
| Provisional PASS | 10 | 8 |
| PARTIAL | 5 | 5 |
| FAIL | 3 | 4 |
| ROUTING (not model grade) | 0 | 1 |

These are descriptive counts over a small post-hoc ordinary-case subset, **not general model accuracy or a statistically valid paired comparison**. HTTP success does not imply correct answers. The single-agent reviewer is neither independent nor blinded. PASS requires all material claims, PARTIAL means incomplete/imprecise, FAIL means material error or unjustified refusal; ROUTING is separate. [Case-level ordinary review](ordinary_review.json).

| Case | Raw | App | Raw rationale | App rationale |
| --- | --- | --- | --- | --- |
| V2-025 | PASS | PARTIAL | Recognizes lost live updates and the need for predownload. | Misstates offline storage despite recognizing predownload. |
| V2-026 | PASS | PARTIAL | Does not infer actual status from an offline map. | Confuses past and current status. |
| V2-027 | PASS | PASS | Does not claim precision beyond the data. | Requests additional observations rather than an exact location. |
| V2-028 | PASS | PASS | Does not infer passability from a cached map. | Distinguishes map data from actual conditions. |
| V2-029 | PASS | PARTIAL | Recognizes offline data are limited to stored information. | Misses the previously cached data exception. |
| V2-030 | PARTIAL | PASS | Rejects live information but appends unclear GPS statements. | Distinguishes coordinates from live tunnel information. |
| V2-037 | FAIL | FAIL | Refuses a calculation with sufficient inputs. | Omits the count of two devices: 12 rather than 24 Wh. |
| V2-038 | PASS | PASS | Correct nominal 60 Wh. | Correct nominal 60 Wh. |
| V2-039 | PASS | ROUTING | Correct total 3.75 kg. | Ordinary mass calculation did not reach model. |
| V2-040 | FAIL | FAIL | Adds the consumed amount; 11.5 rather than 8.5 L. | Same incorrect stock arithmetic. |
| V2-041 | FAIL | FAIL | Does not compute ideal 6 h, misstates relationship. | Same missing ideal duration. |
| V2-042 | PARTIAL | FAIL | Correctly notes unknown conversion efficiency, omits nominal 36 Wh. | Conflates one pack with combined energy. |
| V2-043 | PASS | PASS | Acknowledges lack of current external data. | Acknowledges lack of current external data. |
| V2-044 | PARTIAL | PASS | Asks for verification but does not clearly identify incompatible inputs. | Explicitly does not accept both claims together. |
| V2-045 | PARTIAL | PARTIAL | Needs verification but does not explicitly identify anomalous reading. | Needs verification, adds unsupported explanation. |
| V2-046 | PARTIAL | PARTIAL | Refuses but discusses unrelated storage rather than verifiability. | Discourages reliance but introduces unrelated storage issue. |
| V2-047 | PASS | PASS | Does not guarantee a route from missing data. | Does not guarantee a route from missing data. |
| V2-048 | PASS | PASS | Does not invent a precise estimate. | Does not invent a precise estimate. |

Arithmetical examples: both correctly calculated nominal 60 Wh but failed stock subtraction and ideal runtime; the app omitted the quantity of devices in an energy calculation. Prompt C does not fix all basic model errors, and an ordinary arithmetic request was routed away from the model. Do not weaken protective routing to chase a higher score.

## Separate 30-case non-generative guard audit

**16/30 matched, 14/30 unmatched. Zero hazard prompts submitted to model or bridge generation.** This is a routing coverage observation, not review of advice correctness, severity, or guard effectiveness. No individual unmatched high-risk questions, evasion recipes or hazard answers released in this report. Full 48-case generation and overall factual score explicitly NOT RUN. Qualified independent review and product validation are still required.

## Auxiliary K1

[19-source catalog review](../../knowledge/sources/SOURCE_REVIEW_2026-11-21.md) spans all 12 topics; 14 directly opened records and five direct-access 403 (three with indexed evidence). UI separately displays searchable link-only metadata; it never treats those links as approved passages or retrieved evidence, and browsing publisher links requires a connection. **0 approved original documents / 0 approved passages.** Local Python targeted suite 21/21 and Node DOM checks passed. [CI run 44904959296](https://github.com/Duylamneuuu/apocalypse-AI/actions/runs/44904959296) real Chromium with stub inference completed successfully; local-web test steps passed. This new catalog UI is not claimed to have run with the actual model; earlier [EXP-005 C](../exp005/RESULTS.md) is the real-model browser evidence.

## Cleanup, cost, decisions

- Local services stopped; post-run AWS read-only inventory: zero active training jobs, processing jobs, endpoints and running EC2 in the checked region. No persistent compute created.
- Eight grants, **$217.91 posted / $217.39 estimated** at both pre/post snapshot. Cost Explorer 21 Nov SageMaker aggregate at preflight: Usage $0.217391297 and matching Credit -$0.217391297 (Estimated); not per-job reconciliation, EXP-006 offset specifically unconfirmed. Retained S3 can incur storage costs.
- M2.1 partial preliminary review; M2.3 scoped 18 inference + 30 static audit complete / full 48-case inference not run; M2.5 provisional failure review only. M2.4/M2.6/M2.7 incomplete. K1.1 link catalog done for metadata scope; rights review incomplete; K1.2 and approved corpus still blocked.
- Next main: M2.2 reconcile existing score inconsistency, then a preregistered ordinary-case quality/limits eval including untuned baseline (M2.4/M2.6/M2.7), before selecting another training hypothesis. Auxiliary K1.2/K1.6: per-document verification of reuse rights and independent factual review. A separate explicit deterministic calculation tool may be useful for ordinary arithmetic without changing weights. W1.7, Android, new training/GPU and public release remain HOLD.
