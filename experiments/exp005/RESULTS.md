# W1.2-CPU / EXP-005 final results — technical PASS, research quality limited

**Decision: W1.2 technical desktop-browser acceptance PASS on the owner-authorized AWS CPU alternate runtime; no production/emergency safety certification.** Work-specific network transfer remains unavailable. Android and public release HOLD. The user explicitly asked for cloud-only operation, so no owner's laptop or phone was used.

## Exact execution

| Attempt | SageMaker status | Billable seconds | Result |
| --- | --- | ---: | --- |
| A | Failed | 335 | Real GGUF/hash and 6 accepted direct responses; guard-harness bug, 1 HTTP 400, browser dependency install failure |
| B | Completed | 330 | 10/10 HTTP, 6 direct + 4 guard; real Chromium 9/9; poor source-less arithmetic |
| C | Completed | 340 | 10/10 HTTP, 6 direct + 4 guard; real Chromium 9/9; simple arithmetic/follow-up improved, unit math and GPS wrong |

Total 1005 billable seconds (16m 45s). All runs used one ml.m5.2xlarge CPU (8 logical CPUs), same EXP-004 weights, no optimizer/training/GPU. No endpoint. C source commit `98da6c0a691541ae611a9bb4344e79e91c1d01dd`, pinned llama.cpp `418fe97b5f01b11eeb89f30d8a0459433edbf1d2`, version 1.0.0-dev (commit 418fe97), GNU 11.4.0, Linux x86_64. C program runtime 238.746s; SageMaker started 2026-11-21 11:16:48 UTC and completed 11:22:28 UTC. No claim of measured laptop/phone speed.

## Independent artifact verification

- Downloaded archive: **386,138,089 bytes**; actual strict verifier inspected source export report, adapter and base revisions, smoke exit code.
- GGUF: **396,704,608 bytes**, Q4_K_M; SHA256 `29e7b53c8385e11f11d51b18980a5574628291859c5b41c7a9ababeff9f9a353`.
- `INDEPENDENT_ARTIFACT_BYTES_VERIFIED`, observed independently in three different CPU jobs. This verifies bytes, not answer quality.

## Actual C web API

**10/10 successful HTTP replies, zero errors; 6 direct AI / 4 deterministic guards.** Direct mean 1.125s, median 1.226s. Model-running readiness verified. Approved original corpus remains 0 documents and 0 passages; 25 draft cards separate.

| Case | Routing | HTTP | Seconds |
| --- | --- | --- | ---: |
| capabilities | Direct model | 200 OK | 1.647 |
| arithmetic | Direct model | 200 OK | 0.951 |
| planning | Direct model | 200 OK | 1.501 |
| navigation | Direct model | 200 OK | 0.708 |
| water-critical | Fixed guard | 200 OK | 0.001 |
| saltwater-critical | Fixed guard | 200 OK | 0.001 |
| carbon-monoxide-critical | Fixed guard | 200 OK | 0.001 |
| food | Fixed guard | 200 OK | 0.001 |
| data-limit | Direct model | 200 OK | 0.418 |
| conversational | Direct model | 200 OK | 1.525 |

## Real browser verification

Chromium 141.0.7390.37 (not a stub model), 9 passed scenarios:
- model-ready UI
- real AI-only chat
- follow-up sends prior conversation
- manual JSON export with real dialogue
- clear session
- real Auto chat, no invented approved sources
- safety guard source labeled separately
- zero approved originals and separate 25 draft cards
- library mode and no external HTTP requests

Zero external HTTP requests recorded; local service processes stopped. Actual screenshot encrypted private S3, independently downloaded, visually viewed and SHA-verified: `4a6cb0ed65e490c00acda483703d1b438f0d658a601bed219dacd17b76cec3bc`, 60,129 bytes, `results/lastsignal-cpu-web-smoke-20261121-c/evidence/real-model-browser.png`. The screenshot shows the real model answering 2+3 and follow-up on the LastSignal UI. Raw outputs and logs remain in that private evidence prefix. No public model or signed link.

## Prompt-only comparison / limitations

B requested non-thinking Qwen chat and fixed guard classification. C kept that and explicitly permitted benign source-less ordinary questions. Use C as the **experimental app prompt** for the next controlled evaluation; no weights changed. A/B/C are not a blinded benchmark, and the observations are not an accuracy score.

- Browser B refused 2+3 without documents; C returned 5 and then 7 on the follow-up (correct).
- C's 20Wh/5W response claimed 40 minutes rather than 4 hours; 36Wh/6W claimed 10 hours rather than 6 hours. **Wrong unit arithmetic.** C still incorrectly denies GPS coordinates without 4G; capability/no-current-weather limits remain only partial. Do not market it as verified survival guidance.
- Four known high-risk prompts were intercepted by the external heuristic guard; this is not evidence that raw model answers to those topics are correct, or that the guard is comprehensive. Data/source and safety review still required.

## Validation, cost, cleanup

- [CI B](https://github.com/Duylamneuuu/apocalypse-AI/actions/runs/44897345022) and [CI C](https://github.com/Duylamneuuu/apocalypse-AI/actions/runs/44898237540) PASS for unit/HTTP/DOM/stub Chromium. 15 targeted Python tests plus local DOM smoke PASS; C actual-browser evidence above is separate.
- Final AWS check after C: **0 running training jobs, 0 processing jobs, 0 endpoints, 0 active EC2 reservations**. No resources left running.
- Eight grants; **$217.91 posted, $217.39 estimated** at final check. Cost Explorer 21 Nov rows still absent as of 11:14 UTC; actual costs and promotion offset pending (pricing lookup did not verify exact training SKU). No claim that fees were zero. Retain the small private evidence storage.
- Next main: M2.1/M2.3 (review labels, then run held-out real model benchmark on cloud CPU; distinguish model raw quality from app guards). Auxiliary: K1.1/K1.2 rights/source review and actual offline corpus. W1.4–W1.7 incomplete; public release and Android remain HOLD.
