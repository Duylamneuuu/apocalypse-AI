# R26.5 / W1.3 / W1.6 — web consolidation and no-model regression (23 Nov 2026)

**Status: integrated on the R26 draft branch; scoped functional checks PASS; actual Chromium recheck BLOCKED; W1.7/K1.6/K1.7 still open.** Owner asked to continue while R26.1 is blocked. This is the independent web track, not a new model or safety evaluation.

## Integration and provenance

The six non-board/handoff files changed by [PR #29](https://github.com/Duylamneuuu/apocalypse-AI/pull/29) had exact original Git blob matches on the R26 branch; they were carried forward with attribution to Cursor's source commit `e0ed34d023a9fd57c9ec6b4ee53997a0d9dc6434`. The board/handoff entries below were appended rather than replacing the newer model research history. Original PRs are not merged or closed; base work branch remains unchanged. [Earlier QA report from PR #30](OFFLINE_LIBRARY_RECHECK_2026-11-22.md) is retained as historical evidence only.

- Bilingual VI/EN interface and labels, keyboard shortcuts and skip link, clearer connection and local model state.
- Responsive layout, local chat history opt-in and export feedback, cancellation/error UI.
- Local calculator interface language and exact computation unchanged; library sections remain separate.
- One test-only improvement: optionally select an already installed Chromium via `LASTSIGNAL_CHROMIUM_EXECUTABLE`. Default Playwright behavior is unchanged. No third-party browser download attempted.

No changes to the backend model, source corpus, guards, generation, retrieval policy or model weights.

## Evidence from this checkout

Cloud Work scratch directory, Python 3.12.14, Node v24.22.3, system Chromium 156.0.8078.79. The staged UI code and associated test inputs were checked against the exact Git blobs from the R26 base and PR #29. In particular, legacy retriever and draft data were fetched from the correct branch rather than using the two stale copies noted in the prior report. No actual reviewed corpus was injected for the no-model live HTTP check.

| Check | Result |
| --- | --- |
| Existing document-library structural/rights/context fixtures plus seven focused local HTTP tests for calculator, unavailable model, metadata catalog and manual browsing/search | **22/22 PASS** |
| Existing exact arithmetic calculator | **8/8 PASS** |
| Updated client DOM fixture (local chat stub, history/export, separated library, keyboard, UI language switch) | **PASS** |
| Actual loopback HTTP without installed/ready model, default empty corpus | **8/8 HTTP 200** |
| Real Chromium E2E after explicit local executable selection | **BLOCKED** at launch: socket() operation not permitted; process exited before page inspection. No Chromium result for this combined checkout. |
| New AWS inference / training / GPU | **None** |

### Actual HTTP (no mock model, no corpus fixtures)

A temporary ThreadingHTTPServer bound to an ephemeral 127.0.0.1 port using the existing Handler; shut down/closed in finally. No external model call or publisher fetch. All eight paths returned HTTP 200:

| Endpoint | Result |
| --- | --- |
| /health | local_only true |
| /model/status | model_ready false |
| /library/documents | count 0, original_offline_passage |
| /library/source-catalog | count 22, approved_originals false, link_only_metadata |
| /library/search?q=notebook | count 0 |
| /calculator | 3,119 bytes |
| /calculator.mjs | 9,181 bytes |
| / | 45,861 bytes |

These are real loopback HTTP observations; the Python and DOM tests use synthetic fixtures. No real GGUF or browser UI pass inferred. Existing Chromium evidence from PR #29 remains scoped to its previously tested commit and stub model. Exact observed 0 approved originals, not a full library.

## Next action

Preserve the web-first gate. Independent rights/content review of actual civilian public-preparedness sources remains the product blocker; use the present manual browsing/metadata service until genuinely approved content exists. R26.1 still awaits independent holdout review, authorized artifact access and secure runtime; R26.2 remains HOLD. Android M4/M5, public release and any new paid GPU remain held. No cloud compute or credit incurred during this consolidation.
