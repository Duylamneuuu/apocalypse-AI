# W1.6 / K1.3–K1.7 — offline library functional recheck (22 Nov 2026)

**Scope:** read-only recheck of the existing local web/document utilities, with the model unavailable. No new model comparison, inference, training, dataset, source publication, Android work or AWS spend. No production code changed or release permission inferred.

## Observed local checks

Executed 22 Nov 2026, approximately 20:57–20:59 ICT; Python 3.12.14 and Node 24.22.3.

| Check | Actual result |
| --- | --- |
| Library/document loader, corpus verifier, source-candidate validator, HTTP modes and static safety checks | 48/48 Python tests PASS; 0.610 s |
| Standalone deterministic calculator | 8/8 Node test groups PASS |
| Client DOM fixture | PASS (model status, local JSON export/history, separated library, local paths) |
| Actual default approved corpus | EMPTY; 0 documents, 0 passages, exit 2 (expected) |
| Actual link metadata catalog | 22 link-only records; not approved originals |
| Real local Chromium | BLOCKED: system Chromium startup failed with socket()/ptrace operation not permitted; Playwright bundled browser is not installed. No browser PASS claimed. |

Reproduction commands:

```sh
python -m unittest knowledge.test_document_library knowledge.test_verify_corpus knowledge.sources.test_validate_candidates android.test_modes_http android.test_safety_gate -v
node --test web/test_calculator.mjs
node web/test_client_dom.mjs
python -m knowledge.verify_corpus
```

## Actual loopback HTTP, no model and no fixtures injected

A temporary ThreadingHTTPServer using the existing Handler and default on-disk corpus was bound to an ephemeral loopback port. It was shut down and closed in finally. Seven GETs returned HTTP 200:

| Path | Single-run wall time (ms) | Observed outcome |
| --- | ---: | --- |
| /health | 9.19 | local_only=true; 0 approved offline documents/passages |
| /model/status | 1.49 | model_ready=false |
| /library/documents | 1.31 | count=0; source type original_offline_passage |
| /library/source-catalog | 1.09 | count=22; approved_originals=false |
| /library/search?q=notebook | 1.09 | count=0 |
| /calculator | 0.91 | HTTP 200, 2555 bytes |
| /calculator.mjs | 0.99 | HTTP 200, 5093 bytes |

Wall times are single-request observations on the Work host, not performance or battery measurements for Android. The client DOM and HTTP fixture tests include synthetic data; the actual default corpus has no approved originals. Local execution does not constitute network packet capture or independent content/rights review. No unreviewed passage was promoted.

## Source identity and limits

17 of 19 inspected local Git blob hashes matched the corresponding files on this branch (bridge, guard, UI, calculator, tests, source catalog, corpus implementation and validators). The local legacy draft facts and retriever files did not match their remote blob SHA; these draft contents are not validated, and this is not a claim that the entire branch was tested on a clean checkout. No legacy draft content is approved or used as real-world advice.

## Decision

W1.6 / K1.3–K1.7 remain PARTIAL; this is only a functional regression and empty-state recheck, not W1.7 acceptance. Independent per-document rights, facts and applicability review plus a real approved corpus are still needed. Do not promote model weights based on these tests. Existing M2/M3, Android and public-release gates are unchanged. No AWS operations were performed.
