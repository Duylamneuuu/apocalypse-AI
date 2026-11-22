# WEB-FIRST DELIVERY PLAN — AI Tận Thế / LastSignal

**Owner decision, 2026-11-21:** **Do NOT prioritize Android yet.** First make a **usable desktop/browser web app** with real Qwen3-0.6B V2 inference and a **substantial trustworthy offline document library**. After this works and has been validated, port the same product to Android. This document refines [MASTER_PLAN.md](MASTER_PLAN.md) and the live priority order in [EXECUTION_BOARD.md](EXECUTION_BOARD.md).

**Owner clarification (2026-11-22): global product, Vietnamese-led.** LastSignal is intended for people worldwide; Vietnamese is a priority language, not an audience restriction. Keep Qwen V2 primary and the English-first Lite candidate pending evidence. Language and publisher jurisdiction are separate; do not imply any source applies worldwide or to a user's location without independent contextual review. Default to an all-regions catalog, no geolocation or inferred jurisdiction. Review applicable local context, not just Vietnam. This does not change web/library-first priority or independent review, training, device and release gates.

## 1. What the owner is asking us to build — in order

**Product A remains the star:** the separately fine-tuned **Qwen3-0.6B research model**, now available as a private Q4_K_M GGUF (EXP-004). The AI should do most of the conversational explanation, calculation and planning. It is **not** just a PDF search form. The full product has the AI **plus** a local corpus of trustworthy, clearly attributed texts.

**Next public-facing milestone is a WEB APP, not Android.** A person should be able to open a page on a laptop, see whether the model is loaded, converse in Vietnamese, browse documents without invoking AI, ask questions grounded in stored passages with correct references, and use it with no Internet **after local setup**.

**Later:** reuse web UX, local inference protocol and document/retrieval code for Android; optimize device performance and APK packaging only when web acceptance tests and document coverage are satisfactory.

### Important distinction: "web app" vs remote AI

For the first usable version, the **web UI is opened in a browser, but inference runs on the same computer** with \`llama.cpp/llama-server\` and the real GGUF. The existing Python stdlib HTTP bridge runs on \`127.0.0.1:8000\`; the model server listens on \`127.0.0.1:8080\`. This gives a functioning browser app **without a permanent cloud GPU bill**. Browser access to the page can be offline *after* model/download and data provisioning.

A Vercel/static-hosted page alone does **not** run this server-side local model for visitors; **do not advertise a public hosted demo** until a separate inference deployment architecture and its cost/access implications are explicitly chosen. We are not silently enabling a cloud API, shipping model weights to an untrusted remote host, or claiming WebGPU inference is implemented.

## 2. Existing assets to reuse, not rebuild

- \`android/bridge.py\`: existing localhost Python HTTP bridge with \`/chat\`, \`/health\`, \`/library/cards\`, and source-card endpoints.
- \`android/web/index.html\`: existing minimal browser chat interface; already has AI-only / auto / library modes and browse local draft cards. The path says Android only because the code was originally prototyped for Termux; **it is already a browser-oriented UI**.
- \`knowledge/retriever.py\`: stdlib BM25 over \`knowledge/v1/facts.jsonl\`; currently only 25 **AI-authored unreviewed paraphrases**, NOT the complete vetted document library.
- \`model/EXP004_CHECKPOINT.md\` and \`experiments/exp004/RESULTS.md\`: **real** V2 GGUF from EXP-004, 396,704,608 bytes, SHA256 \`29e7b53c8385e11f11d51b18980a5574628291859c5b41c7a9ababeff9f9a353\`; stored in private S3 archive; AWS llama-cli smoke passed, **not yet independently verified on a desktop**.
- \`benchmarks/v2/posttraining_48.jsonl\`: 48 new research questions, 8 categories; not expert-verified or a preregistered blind holdout.
- This is a **one-repository project**. Put desktop/web-specific startup/docs under \`web/\`; avoid copying/forking the bridge into a second divergent implementation unless there is a documented reason.

## 3. Definition of success: usable web app + genuinely useful reference pack

### W — Browser-based local AI app

| ID | Required capability | Acceptance / proof |
| --- | --- | --- |
| **W1.1** | **Desktop launcher** for GGUF + \`llama-server\` + existing HTTP bridge | Reproducible no-cloud command; checks binary/model hash; binds ONLY loopback; readiness and cleanup. Run test with a stub/real runtime; no fabricated PASS |
| **W1.2** | **Actual model inference** in a desktop browser, using V2 GGUF | 5+ Vietnamese prompts, history/context test, error/retry case; output + timing + exact hash saved |
| **W1.3** | Desktop-friendly clear chat UI | Responsive layout, readable text and sources, ability to submit/cancel, clear history, loading/failure states; keyboard usable |
| **W1.4** | Three honest modes | AI-only must not pretend to cite; auto uses **real** source passages when found; library-only must work when model is stopped |
| **W1.5** | Local data persistence and export | On-device conversation save/delete and export; privacy constraints explained; no silent cloud logging |
| **W1.6** | Basic web application tests | Unit + HTTP/UI smoke cases covering input validation, no model, no source, wrong source, bad JSON, offline asset serving, UTF-8 Vietnamese |
| **W1.7** | Complete web MVP proof | Open via localhost, 10+ real responses, no outbound inference, documents browse, screenshots/logs, known limitations; mark DONE only with evidence |

**MVP means usable, not necessarily publicly hosted**. Prefer no complex frontend framework until existing HTML/Python is proved inadequate. This is a hobby project and the compact model may have limits.

### K — Full offline reference library (more than 25 cards)

**Definition of "đầy đủ" for the first version:** broad coverage of the essential domains below, with **actual retained passage/text** locally readable and searchable, not merely a URL list or AI summary. No bounded corpus can cover every emergency; publish a coverage matrix, known gaps and update dates.

| ID | Corpus deliverable | Acceptance / proof |
| --- | --- | --- |
| **K1.1** | Source inventory, rights matrix and 12-topic coverage checklist | For each source record title, publisher, official URL, revision/date, topic, exact permitted reuse/license/permission, language, format, downloaded status and verified review status |
| **K1.2** | Authorized offline documents | Fetch and store ONLY permissible original content or explicitly licensed excerpts, immutable file hash, source manifest; skip or link-only when rights unclear |
| **K1.3** | Document parser + stable passages | UTF-8 plain-text or page/section records with document ID, page/section, original title and citation link; extract responsibly; no invented source words |
| **K1.4** | Offline search engine | Vietnamese accent-insensitive search and BM25 over passages; predictable ranking; no network dependency; direct browse by topic/document |
| **K1.5** | Model-integrated reference mode | Answer uses actual retrieved section text, displays traceable citations to locally stored passages, distinguishes unknown/missing source; model is still primary explainer |
| **K1.6** | Source accuracy and retrieval quality | Human/source review of high-risk facts, version/date checks, tests for missing/contradicting sources and nonrelevant retrieval; documented coverage/gaps |
| **K1.7** | Library UI | Topic catalog, document detail, offline source page/excerpt, search highlighting where safe, manual browsing without AI |

**Coverage v1 — 12 topics** (create a matrix with each row audited, not an arbitrary page count):

1. Water and contamination (including chemical vs microbiological risks).
2. Food, spoilage, storage and post-disaster contamination.
3. First aid / acute illness **with strict verified-source and escalation limits**.
4. Fire, smoke, carbon monoxide and indoor fuel hazards.
5. Electrical hazards, generators and portable power.
6. Floods, storms, earthquakes and common environmental hazards.
7. Shelter, temperature exposure and safe heating.
8. Sanitation, hygiene and waste handling.
9. Navigation, offline maps and GPS limitations.
10. Communication, emergency alerts, rescue signals and offline device limits.
11. Basic supplies, resource planning, household preparedness.
12. Accessibility, vulnerable people, pets/family and contingency checklists.

**Coverage gate:** Every topic has at least one authoritative reference under review with permission status; before declaring the *offline pack* "complete for v1", each topic needs **real offline searchable passages**, explicit source provenance, reviewed high-risk claims and a documented gap register. Numbers of documents/pages alone do not pass the gate. Third-party PDF/website text is not automatically redistributable. **Don't simply dump entire copyrighted manuals into GitHub or APK.**

## 4. Work order — WEB + LIBRARY before Android

| Stage | Primary | Parallel allowed | No-go |
| --- | --- | --- | --- |
| **Stage 0** | Verify portable GGUF transfer path / archive hash (M1.3–M1.4); build W1.1 desktop launcher using existing backend without weights | K1.1 coverage/rights registry | No Android device/Termux work, no new training |
| **Stage 1** | Actual web AI chat (W1.2) + desktop UI W1.3 and basic tests W1.6 | Source acquisition K1.2 only for clearly permitted content | No public hosted endpoint |
| **Stage 2** | Reference pack K1.2–K1.4 & library UI K1.7 | W1.4 three modes with honest source/provenance labels | Do not call existing 25 draft cards a full library |
| **Stage 3** | Web RAG integration K1.5, reviewing high-risk facts K1.6 | Benchmark the *actual* GGUF and failure handling M2.x | No claims of zero errors or certified emergency advice |
| **Stage 4** | W1.5/W1.7 web acceptance, source coverage sign-off, model/error decision | Only bounded M3 improvement if a clear reviewed evaluation warrants it **and** AWS credits are reconciled | No new feature sprawl |
| **Stage 5** | **Only now** restart Android M4/M5 by porting the proven web app & corpus | Model research/open-source preparation with explicit separate gates | No premature APK/Play Store work |

**GPU rule remains:** no new paid job until outstanding EXP-002/003/004 Cost Explorer Usage/Credit checks are resolved and there's a testable hypothesis. The user's $50 caution threshold is not a hard billing cap. Keep existing scheduled billing monitoring, do not create duplicate monitors.

## 5. Integration design — preserve AI as the lead feature

\`\`\`text
Browser (desktop initially)
   ├─ AI Chat ───────────────┐
   ├─ Ask with sources ──────┤--> Local Python bridge (127.0.0.1:8000)
   └─ Browse library ───────┘       ├─ llama.cpp + lastsignal-v2-q4 GGUF (127.0.0.1:8080)
                                    ├─ Local document manifest / original passages
                                    ├─ BM25 offline search over text
                                    └─ experimental risk/uncertainty UI
\`\`\`

A model answer can come from its reasoning for a general question. When an answer depends on source facts, the bridge should retrieve **real verified passages**, expose their stable citation IDs and provide the model with those passages. If sources are absent or uncertain, the app must not fabricate them. Manual search must work without the LLM. The current 25 AI-authored snippets should remain labeled draft until independently verified; they are **not automatically promoted to trusted training or source material**.

## 6. Test and handoff artifacts (required)

- \`web/README.md\`: one-command local launch, model location/hash, prerequisites, troubleshooting.
- \`web/\`: shared frontend/backend launcher/integration, no separate copy of the entire legacy server unless justified.
- \`knowledge/sources/\`: source registry, coverage matrix, rights audit and downloaded legal materials only.
- \`knowledge/processed/\`: normalized passage manifests, hashes, extraction code, QA (no unlicensed text).
- \`tests/\` and \`web/tests/\`: backend/HTTP/search/UX regressions; mark mock vs real GGUF tests honestly.
- \`docs/EXECUTION_BOARD.md\`: **single live status**, W/K tasks + M1 transfer dependencies, Android explicitly **HOLD**.
- \`docs/WORK_HANDOFF.md\`: append evidence and next task ID after every PR.

## 7. Next work items — fixed priority, no more random experiments

1. **W1.1** Build and test a desktop local-launch workflow that reuses the existing chat bridge; verify only mocked runtime until private V2 GGUF is retrieved.
2. **K1.1** Research authoritative reference sources with clear offline redistribution permissions, draft the 12-topic coverage and rights manifest. Do not claim citations imply permission.
3. **M1.3–M1.4** Privately transfer and hash EXP-004 GGUF; then W1.2 test real web AI conversation.
4. **K1.2–K1.4** Build the real, legal offline library and passage search.
5. **K1.5/W1.4/W1.7** Integrate AI + source citations, verify full web workflow and testing; then proceed to Android.

**Owner intervention:** primarily for device/desktop transfer access, release authorization and actual payment surprises. Routine GitHub edits and plan/source inventory can continue autonomously.

**Note:** Existing \`docs/MASTER_PLAN.md\` M4/M5 Android tasks remain valid, but their scheduling priority changes: both are **HOLD until W1.7 and K1.6/K1.7 gates are satisfied**. Do not delete historical task IDs, screenshots or benchmark evidence.
