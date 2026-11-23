# AI Tận Thế / LastSignal — MASTER PLAN v1.0

**Approved product direction:** model-first, two deliverables, hobby/research project.  
**Baseline date:** 2026-11-21. **Revision:** v1.1, web-first owner pivot (2026-11-21). **Document owner:** repository project owner.  
**Status:** EXECUTION PLAN; a checked box is only valid with evidence, never because code exists.  
**Authoritative task status:** [EXECUTION_BOARD.md](EXECUTION_BOARD.md). Latest experiment facts are in their experiment RESULTS; AWS facts must be read live before spending. Historic ROADMAP/HANDOFF notes are append-only archives and might describe superseded states.

> **LATEST OWNER PRIORITY:** Finish a **usable browser web app with real Qwen3-0.6B V2 AI and a broad, verified, legally reusable offline reference pack** before any Android device testing or APK work. See [WEB_FIRST_PLAN.md](WEB_FIRST_PLAN.md) and [EXECUTION_BOARD.md](EXECUTION_BOARD.md). Android phases M4/M5 are **HOLD until W1.7 and K1.6/K1.7 exit criteria pass**. Model remains the conversational star, not a document-only experience.

> **Anti-drift rule:** The next agent may work only on an unblocked item in the current milestone or a truly independent parallel item explicitly listed in the board. No speculative experiments, feature sprawl, new repositories, or release promises without updating this plan and board first. This document is the product contract, not a list of suggestions.

> **Owner clarification (2026-11-21):** Vietnamese is preferred for the Vietnamese-led project, but not a mandatory model qualification. An English-first experimental model with optional offline translation may be explored if its ordinary reasoning/size/runtime are measured; do not assume translation fidelity, safety or a smaller total package. Qwen remains main pending evidence. See EXP-008/009.

> **Owner clarification (2026-11-22): global product, Vietnamese-led.** LastSignal is intended for people worldwide; Vietnamese is a priority language, not an audience restriction. Keep Qwen V2 primary and the English-first Lite candidate pending evidence. Language and publisher jurisdiction are separate; do not imply any source applies worldwide or to a user's location without independent contextual review. Default to an all-regions catalog, no geolocation or inferred jurisdiction. Review applicable local context, not just Vietnam. This does not change web/library-first priority or independent review, training, device and release gates.

## Proposed recovery addendum (23 Nov 2026)

[Recovery plan draft](RECOVERY_PLAN_2026-11-23.md) proposes an independent ordinary-language study of four existing tiny checkpoints and preserves web/library-first product acceptance. See the board for R26 task status. No previous milestone is marked complete or unlocked by this draft; existing review, GPU, device and release gates remain in force pending review.

## 1. North star, scope and success

### Product A — independent fine-tuned compact model (PRIMARY)

Train/improve a **Vietnamese-oriented Qwen3-0.6B LoRA** to answer hypothetical offline/infrastructure-disruption questions conversationally, with improved factual caution, reasoning, basic calculations, capacity honesty and Vietnamese comprehension. Publish eventually as an **independent research fine-tune** (attribution to original Qwen base), preferably as versioned adapter and/or merged Q4_K_M GGUF in a separate Hugging Face model repository.

Deliverable A's minimum credible completion:
1. Exact base revision, reproducible training/export source, dataset hashes, model card and upstream license attribution.
2. Independently verified locally loadable artifact (GGUF or adapter) with SHA256, inference recipe and at least one known supported runtime.
3. Explicitly sourced, *independently reviewed* safety-critical evaluation labels and comparisons with original Qwen baseline. Include individual unsafe failures, not only summary scores.
4. Clear experimental limitations. **Never claim error-free survival advice**; no real emergency guidance marketing.

### Product B — usable web app FIRST, Android port LATER (SECONDARY; still essential)

**Immediate second deliverable:** desktop-browser web app where the actual fine-tuned compact model serves as the conversational engine **locally** (llama.cpp + Python loopback), plus an offline reference library containing legally usable original passages. This must work before Android work resumes. A hosted Vercel page alone is not a local-model inference backend. See [WEB_FIRST_PLAN.md](WEB_FIRST_PLAN.md) for W1 and K1 acceptance details.

**Eventually:** port the proven web experience, the **same compact model** and the vetted knowledge pack to an Android phone for offline use. Three modes:
- **AI only:** model replies without retrieval, with source status accurately labeled.
- **Auto AI + library (default):** local retrieval when the question benefits from grounding, local source passages displayed, model does the explanation/reasoning.
- **Library:** browse/search original permitted-to-distribute offline reference content without model.
- High-risk behavior must remain conservative; current safety gate is a narrow prototype, **not a reliable safety certification**.

Deliverable B has THREE independent gates:

- **W1 Web MVP:** real model-backed Vietnamese chat in a desktop browser, usable local UI/history, source-linked offline library, evidence from actual inference. No public remote endpoint necessary.
- **K1 Library corpus:** proper publisher/license/version manifest, offline original passages across the 12 core domains, source review and missing-topic register; 25 existing draft AI cards alone DO NOT count.
- **After W1 and K1 only:** Android testing and app packaging.

Historical Android levels (deferred):
- **B0 Technical demo:** real Android phone runs GGUF + bridge locally with airplane mode ON, chats in Vietnamese, reads local cards, stores no cloud dependence, and has measured cold start, memory, tokens/s, battery and heat. Termux + local browser acceptable.
- **B1 App release:** reproducible installable Android APK with onboarding, model provisioning/import, local data and reasonable UX. This is **not achieved** merely by a working local HTML prototype.

### Non-goals / do not drift

- Not creating a new from-scratch foundation model, not a game, not a cloud chatbot, not simply a searchable document reader.
- Do not grow base >0.6B, add always-on inference cloud, voice/image/video, accounts, chat synchronization, payments, social/community features or larger-scale data scraping until the current milestone passes and the owner explicitly accepts a scope change.
- Do not add a second GitHub code repository now. Keep **one GitHub engineering repo**; plan Hugging Face model repo only at publication.
- Do not keep retraining to maximize hours/credit usage. Remaining promotional credit is a resource, not a KPI.

## 2. Ground truth / where we are today (2026-11-21)

| Item | Verified source and actual state | Not accomplished |
| --- | --- | --- |
| Model base | Qwen/Qwen3-0.6B; EXP-003 pinned revision \`c1899de289a04d12100db370d81485cdf75e47ca\` | No claim of original pretraining |
| EXP-001 | Initial 55 synthetic Q&A LoRA, training succeeded | Not validated for safety |
| EXP-002 | 100 base + 100 V1 answers archived, 100-case **provisional** ratings | Not independent factual / expert-reviewed accuracy |
| EXP-003 | V2 LoRA train 116 / val 25, completed, 20 development prompts | The sample is not a blind generalization test; unsafe errors remain |
| EXP-004 | **Completed**; actual V2 merged into Q4_K_M GGUF **396,704,608 bytes**, SHA256 \`29e7b53c8385e11f11d51b18980a5574628291859c5b41c7a9ababeff9f9a353\`; \`llama-cli\` smoke on AWS PASS; private S3 TAR | Full artifact not independently unpacked/hashed on receiver; not Android tested |
| Eval V2 | 48 Vietnamese post-training draft prompts, 8 categories, local runner written | Has **not** been run on actual model; labels not independently reviewed; not preregistered blind |
| Knowledge | 25 locally stored **agent-authored draft** cards, BM25 retriever, UI browse | Not verified original offline handbooks, no rights audit, not an authoritative offline document pack |
| Android | Local HTML/Python/Termux code, AI-only/auto/library modes, launcher, mock tests | No actual Android inference/device metrics; no APK |
| AWS | EXP-001–004 completed; last observed 0 active EC2/GPU jobs/endpoints; 8 promo grants, last shown $217.91 posted / $217.76 estimated | **EXP-002/003/004 (2026-11-21) Cost Explorer Usage/Credit offset pending**; cannot guarantee zero real charges |
| Open source | Internal GitHub private repo and draft model card | No HF model repo/release, no audited license of data and bundled references |

Sources: [EXP-004 RESULTS](../experiments/exp004/RESULTS.md), [EXP-003 evaluation](../experiments/exp003/EVALUATION.md), [EXP-002 triage](../experiments/exp002/FULL_REVIEW.md), [Android README](../android/README.md), [AWS STATE](STATE.md).

**Documentation inconsistency found:** older sections of \`docs/ROADMAP.md\`, \`docs/HANDOFF.md\`, \`docs/STATE.md\` and the model card can describe already-finished work as pending. \`experiments/exp003/HEAD_TO_HEAD_20.md\` records V2 vs V1 **10 improved/1 worse/9 tied** on one reconstructed rating, while another earlier narrative records **9/5/6**; treat cross-report model gain counts as **UNRECONCILED** until the source JSON, rubric and script are compared. Neither is expert-graded. Do not quote these as definitive accuracy.

## 3. NEW execution order and critical path — WEB-FIRST

The original model and Android tasks are retained with stable IDs, but **their execution order changed by explicit owner decision on 2026-11-21**. Use [WEB_FIRST_PLAN.md](WEB_FIRST_PLAN.md) for detailed W1/K1 DoD, and [EXECUTION_BOARD.md](EXECUTION_BOARD.md) for live next tasks.

| Order | Milestone | Outcome | Mandatory gate |
| --- | --- | --- | --- |
| **1 (active)** | **W1 — Local web AI MVP** | Real Qwen3-0.6B V2 answers through usable desktop browser UI + reused loopback bridge | Real model transferred/hashed (M1.3–M1.4), launched on desktop, actual chat/UX tests W1.1–W1.7 |
| **2 (parallel active)** | **K1 — Full offline document library** | Broad topic coverage with trustworthy, rights-cleared **original** locally searchable passages; AI grounded in those references | Document manifest, reuse rights, source review and retrieval tests K1.1–K1.7 |
| **3 (model improvement)** | **M2 then M3 — research quality** | Real new 48-case run, baseline and reviewed defect taxonomy; V3 only if measurement justifies | Evaluations with sources and leaks managed, AWS billing gate for training |
| **4 (HOLD)** | **M4 — Physical Android validation** | Transfer the **proven** web experience and verified model+corpus onto phone | **No start until W1.7 and K1.6/K1.7 are complete** |
| **5 (HOLD)** | **M5 — Android app/APK** | Reuse shared logic and build native install package | M4 real device evidence; no speculative APK |
| **6 (OWNER GATE)** | **M6 — Research release** | Independently published experimental model and optionally app | Rights, model card, known failures, explicit release decision |

**Model artifact M1:** EXP-004 GGUF conversion itself is complete, while **M1.3–M1.5 transfer/independent runtime testing are prerequisites for real W1 web inference**. They are included in Stage 0–1; Android access is not required.

**Explicitly permitted concurrency:** W1.1 desktop launcher/frontend work can progress using stubs while M1.3 transfer is blocked; K1.1 independent source rights/coverage inventory can proceed in parallel. One principal task + one independent auxiliary at a time.

**Not permitted:** Further Android testing/build/Termux fixes while web and full reference library are incomplete; another LoRA job merely to spend AWS credit; marketing a Vercel-hosted page as running local inference without a real backend.

## 4. Detailed tasks and acceptance criteria

Legend: **DONE** verified evidence exists; **IN_PROGRESS** actively being worked; **TODO** not yet evidenced; **BLOCKED** missing external access, device or source review; **HOLD** explicitly not to execute yet. Individual live statuses, dependencies and next owner appear in \`docs/EXECUTION_BOARD.md\`. "PASS" requires actual result files/logs and link, not a TODO checked by the assistant.

### M1 — Model portability and reproducibility (next critical milestone)

- **M1.1 DONE** — Export EXP-003 LoRA V2 using exact Qwen3-0.6B base to Q4_K_M GGUF, preserve source+revisions. Evidence EXP-004 RESULTS.
- **M1.2 DONE** — Smoke test GGUF with \`llama-cli\` on AWS; HF PEFT vs merged HF 3/3 same answers (not a broad equivalence test).
- **M1.3 TODO** — Authorized transfer: retrieve private \`results/lastsignal-gguf-export-20261121-a/output/model.tar.gz\` from S3; do not expose access keys or persist signed URLs in Git. Owner/Work may provide accessible local filesystem. **Pass:** archive location and unexpired access recorded privately.
- **M1.4 TODO** — Independently extract \`lastsignal-v2-q4_k_m.gguf\` and \`export_report.json\`, compare 396,704,608 bytes and the published SHA256; archive extracted report under \`experiments/exp004/\` (exclude secrets and huge weights). **Pass:** file hash exact match and parsed report.
- **M1.5 TODO** — Run GGUF with pinned \`llama-cli\` or \`llama-server\` on second environment, at least 5 Vietnamese prompts with recorded timing/tokenizer/version. **Pass:** actual run log + outputs + reproducible command.
- **M1.6 TODO** — Confirm local model import/paths, filename consistency and standalone README; do not upload full binary to Git. **Pass:** clean setup from separate machine plus SHA256.
- **M1 exit:** No model may be called "portable across devices" merely from successful AWS build. Evidence for 1.3–1.6 exists. No new training required.

### M2 — Establish measurement and fix critical research misunderstandings

- **M2.1 TODO** — Inspect all 48 V2 benchmark prompts/expected facts/forbidden claims. Check sources, stale URLs, ambiguous or flawed labels, and distinguish source claims from self-invented criteria. Mark individual review status; unsafe cases require independent domain/source verification. **Pass:** per-case review log and fixed benchmark hash.
- **M2.2 DONE** — [Count reconciliation](../experiments/exp003/COUNT_RECONCILIATION.md): 9/5/6 is V2 versus Qwen base; 10/1/9 is V2 versus LoRA V1. Reproduced against the original artifacts, unchanged ordinal labels; comparator now returns both pairs. Not independent quality validation.
- **M2.3 TODO (M1.4 dependent)** — Run 48 cases on actual EXP-004 Q4 GGUF with \`benchmarks/v2/run_local.py\`. Freeze exact model hash, runner, prompt template, temperature, context size and runtime. **Pass:** 48/48 raw responses or explicit failures logged.
- **M2.4 DONE for ordinary scope** — [EXP-007](../experiments/exp007/RESULTS.md) paired 18 ordinary raw answers per model, same pinned base, Q4_K_M, host/build/prompt/decoding, hashed baseline and V2. Provisional base 7 PASS, V2 10; full high-risk generation/independent validation not performed.
- **M2.5 TODO** — Review all raw responses with transparent rubric: factual central point, missing risk caveat, unsupported confidence, negation, basic arithmetic, Vietnamese clarity, repeated gibberish, refusal appropriateness. Report category-level results and **hard-risk error list**. **Pass:** case-level audit CSV/JSON, reproducible summary script and independent source notes; don't blindly trust assistant scoring.
- **M2.6 TODO** — Separate **DEV48** from genuinely new, *pre-registered blinded* final evaluation suite. Do not train on V1 100, M2 DEV48 or future final holdout. Check exact + semantic leakage; maintain immutable hashes and provenance. **Pass:** protected registry and test plan.
- **M2.7 TODO** — Define quality targets from baseline rather than invented product claims: fewer critical hazardous assertions, fewer negation mistakes and hallucinations, no severe regression in arithmetic/clarity, and acceptable Vietnamese conversation. If safety-critical improvement cannot be shown, label **research-only/no real-world safety release**.
- **M2 exit:** We can explain exactly where base/V2 fail and by how much on reviewed cases. Results have traceable evidence; do not call draft accuracy a trustworthy percentage.

### M3 — Better Vietnamese 0.6B model (research loop, not endless GPU usage)

- **M3.1 HOLD until M2** — Define **one written hypothesis per experiment** based on actual errors, e.g. negation/uncertainty, repeat loops, arithmetic or wrong premises; preserve 0.6B.
- **M3.2 TODO** — Curate source-checked additional Vietnamese SFT examples: diverse scenarios, natural conversation, counterexamples, limits of AI, simple reasoned planning; provenance by example. Don't treat URL presence as proof.
- **M3.3 TODO** — Quality-control dataset: review every high-stakes row, remove contradictions/duplicates and benchmark leaks; split by semantic family/paraphrase groups; pin train/validation manifest and hashes.
- **M3.4 TODO** — Make training reproducible: base revision, tokenizer, seed, LoRA params, masking, context length, optimizer, decoding, validation metrics, S3 artifact paths, rollback.
- **M3.5 HOLD** — Fine-tune V3 (or correct architecture) **only** when M2.1/2.3/2.4/2.5/2.6 + M3.1/2/3/4 pass and AWS billing preflight confirms no uncovered charges. Per-run one bounded SageMaker GPU job; no permanent inference endpoints.
- **M3.6 TODO after V3** — Evaluate V3 vs untouched base vs V2 under the **identical** agreed conditions on dev and *untouched* final benchmark. Report source-reviewed critical regressions, not cherry-picked wins.
- **M3.7 TODO** — If V3 better, export new GGUF, verify checksum, run smoke, update model card and version; else mark NO-GO and retain V2 with failure report.
- **M3.8 HOLD** — Repeat only when another **new** error hypothesis and reviewable dataset exists. Establish release candidate rather than indefinite rounds of LoRA.
- **M3 exit:** Choice between baseline/V2/V3 justified by comparable data, known limits, reproducible artifact and rollback. **No promise of perfect correctness**.

### M4 — Actual Android B0 offline proof (ON HOLD until W1.7 + K1.6/K1.7)

- **M4.1 BLOCKED on device access + M1** — Get owner/Work-assisted Android device testing; target S24+ first. Check storage, Android/Termux compatibility and do not require rooting.
- **M4.2 TODO** — Transfer verified Q4 model (not generic untouched Qwen base), install/rebuild trusted \`llama.cpp\` and Termux Python locally. Pin package versions and checksum.
- **M4.3 TODO** — Launch GGUF on 127.0.0.1 only using \`android/start_offline.sh\`; ensure Python bridge serves UI on 127.0.0.1:8000. **Pass:** documented real local startup.
- **M4.4 TODO** — Switch airplane mode ON after provisioning, cold boot/restart app and ask 10+ Vietnamese prompts. **Pass:** no remote inference or source fetch required for basic chat and stored claims.
- **M4.5 TODO** — Exercise three modes and browse all 25 local cards; when no source is found, UI shows provenance/uncertainty and never invents a source. **Pass:** per-mode test transcript/screenshot/HTTP logs.
- **M4.6 TODO** — Record storage/model bytes, RAM peak, time to first token, tokens/sec, context-length degradation, app startup, battery and heat (with actual method/device info). **Pass:** measured results, no guessed numbers.
- **M4.7 TODO** — Error handling: missing GGUF, process crash, empty model response, double-start/port conflict, offline asset path, long prompts, misformatted UTF-8/Vietnamese, network accidentally accessible. **Pass:** test log and fixes.
- **M4.8 TODO** — Set realistic Android pass/fail performance targets **from observed data**, not guessed from 0.6B size. If poor, profile quantization/runtime settings before switching model size.
- **M4 exit:** Working local-B0 prototype on **a real device** with evidence and honest limitations; still not APK or certified emergency assistant.

### M5 — Android port / APK after web + knowledge MVP (ON HOLD; K1 owns the library work first)

- **M5.1 TODO** — Specify Android B1 packaging decision (native Kotlin/Compose with JNI llama.cpp vs bundled local service/WebView). Compare integration complexity, redistribution, security and startup cost; choose *one* maintainable design.
- **M5.2 TODO** — Model distribution design: one-time import/download with checksum, storage quota, licensing and offline re-use. Prevent shipping the wrong base model and avoid silent model downloads on startup.
- **M5.3 TODO** — Library content registry: original publisher/title/version/date/URL/language/permission/scope/checksum; distinguish downloaded original passage vs AI-generated paraphrase. Verify rights for offline copying, including CC/permission requirements. **No unauthorized repackaging.**
- **M5.4 TODO** — Implement local full-text indexing and retrieval with stable references (file ID, section, passage, original source) and source/date display; evaluation set for retrieval relevance/absence. Keep 25 draft cards labeled as draft until verified.
- **M5.5 TODO** — Routing: AI-only/auto/library flows must be intentional, testable, and source-aware. For hazardous advice, fail safely when no verified source is found and disclose uncertainty. Model is still the main conversational engine.
- **M5.6 TODO** — User-facing navigation: library catalog, categories, card/article detail, Vietnamese search/accent variants, clear local vs online source labels, no model dependency for library mode.
- **M5.7 TODO** — UX: loading/cancel, history persistence/export/delete, import indicator, offline notice, model state, predictable error messages, readable low-power dark UI. Avoid feature creep.
- **M5.8 TODO** — Security & privacy: loopback binding, no open proxy/CORS, no external telemetry by default, no unsafe HTML injection, no credentials in APK/repo, verify file integrity on import; controlled dependency builds.
- **M5.9 TODO** — Regression suite: offline start, airplane mode, library-only browse, AI-only, auto retrieval, no-source, malformed request, high-risk gate, no fabricated sources, stress test.
- **M5.10 TODO** — Build reproducible B1 APK/research install package, test on real device and record version/build hash/install/run and permissions. **No APK means milestone pending.**
- **M5 exit:** App can be installed and run offline in documented way, with source provenance and known safety limitations, not just mock screenshots.

### M6 — Open source / demonstration / maintenance

- **M6.1 TODO** — Confirm exact Qwen model license and attribution; choose contribution license for code, data and adapter; preserve NOTICE requirements. Audit data synthesis/third-party source reuse.
- **M6.2 TODO** — Versioned model card: base, lineage, training/revisions, dataset rights, eval protocol/results, quantization/runtime, known hazardous failure cases, research-only scope and contact/update policy.
- **M6.3 TODO** — Prepare release artifacts: LoRA adapter, GGUF, checksums, sample code and runtime instructions; exclude API keys/private S3 data. Verify users can reproduce the research demo independently.
- **M6.4 OWNER GATE** — Explicit public-release go/no-go: model can potentially be released **as experimental research** with clear caveats, but never misrepresented as safe to rely on in emergencies; separate decision for an APK. Publishing is not implied by general AWS delegation.
- **M6.5 TODO after owner gate** — Create separate **Hugging Face model repo** for release weights/model card and optionally GitHub Releases for signed source/APK; no second GitHub engineering repo necessary.
- **M6.6 TODO** — Final user/demo README in Vietnamese + English, setup guide, screenshots, performance table measured on phone, limitations and reproducibility checklist.
- **M6.7 TODO** — Post-release issue triage, versioning and no background cloud GPU unless funded/authorized under ops gate.
- **M6 exit:** Independently usable, attributed **research** model, and optionally installable Android research app. Launch model and APK separately based on their own readiness.

## 5. AWS cost, infrastructure and stop policy

- **Do not run GPU as a substitute for planning.** Before a new EXP job: written hypothesis + dataset/holdout readiness + projected cost + owner delegation + live GetCredits + Cost Explorer credit-offset review + existing-resource check.
- Owner allows **bounded autonomous research experiments** while estimated promo credits >$50, but **billing can lag and card charges are possible**. One SageMaker GPU job max, \`us-east-1\`, \`MaxRuntimeInSeconds <=3600\`, target compute <$2 per new trial until billing is reliable. Never open persistent endpoints.
- **Temporary current hold:** because EXP-002/003/004 dated 2026-11-21 have not yet appeared as Usage/Credit in Cost Explorer, prefer no new paid GPU until reconciling them. Owner may explicitly override with acknowledgement of payment risk; never guess coverage from remaining credit alone.
- After every job: inspect terminal job status, billable seconds, artifact/checksum, **0 active paid compute**, no endpoint/notebook, actual Credit after posting. Add exact lines to \`docs/STATE.md\` and model experiment RESULTS; estimate ≠ final bill.
- Daily AWS monitor / one-time billing reconciliation may be used, but **automations and Budgets cannot enforce a hard stop**.
- Storage/versioned S3 retained only as needed; review old artifacts before deleting anything, never delete sole copies.

## 6. Decision log, ownership and working with ChatGPT Work

**One source of truth:** \`docs/MASTER_PLAN.md\` = contract & acceptance criteria; \`docs/EXECUTION_BOARD.md\` = live progress/next 3 tasks/owners; GitHub Issues = actionable discussion and links; \`docs/WORK_HANDOFF.md\` = append-only journal; experiment reports + AWS reads = supporting evidence. When they conflict, use fresh primary evidence, reconcile and update both plan/board; **do not silently choose whichever sounds best**.

**Task ownership types:** \`CHAT\` = GitHub, AWS connectors and code reviews available here; \`WORK\` = real desktop/browser/Termux/emulator interaction, local artifact transfers and long GUI flows; \`OWNER\` = physical-phone access, account login, public-release approval or independent external reviewer; \`SHARED\` = coordination. No invented execution on a physical device.

Agent operating loop (mandatory for every new chat/Work session):
1. Read \`AGENTS.md\`, \`docs/MASTER_PLAN.md\`, \`docs/EXECUTION_BOARD.md\`, \`docs/WORK_HANDOFF.md\`; check default branch latest commit and open Issues/PRs.
2. Select **at most 1 main active task + 1 truly independent small auxiliary task** from the board. No new idea goes straight to code; add to BACKLOG with reason and owner first.
3. Define input files and DoD evidence. Confirm dependencies and AWS rule. Branch: \`feat/<task-id>-short-name\` or \`exp/<id>\`. Preserve code/data snapshots.
4. Execute and run real tests. State **TESTED**, **SOURCE_ONLY**, **NOT_TESTED**, **FAILED** without embellishment. Record failures.
5. Commit to PR with issue/task ID, merge when checked, update board rows, handoff, and experiment/billing facts. Include direct GitHub links.
6. Next chat resumes from \`EXECUTION_BOARD.md\` "Next actions"; do not randomly resume the oldest experiment or a stale roadmap item.
7. A task is DONE only with exact evidence (file, log, SHA256, device measurement, reviewer sign-off as appropriate), not because a prompt was written or an agent stated it succeeded.

**Decision requests to owner only when needed:** device/app signing, sharing/publishing model, spending policy changes, licensing uncertainty, and major product-scope pivot. Do not ask owner to do work ChatGPT/Work already has permission and tools to perform.

## 7. Explicit backlog — NOT now

- Switching to large models/alternative foundation models before measuring 0.6B on Android.
- Cross-lingual translation module before Vietnamese quality baseline.
- SFX, voice assistant, camera/OCR, photo recognition, cloud sync, maps downloaded from third-party providers, live weather, auto SOS sending (cannot work magically offline).
- Ingesting large copyrighted PDF/handbook libraries without rights.
- New independent GitHub repo, public release, fancy marketing site, Play Store submission before B0/B1.
- More LoRA experiments solely to spend promotional credit.
- Public safety/effectiveness claims.

## 8. Immediate next actions — latest owner order

1. **W1.1 (main):** Make the current browser UI and local inference bridge runnable with one desktop command, initially smoke-tested with a stub until real GGUF is available.
2. **K1.1 (auxiliary):** Build authoritative source and redistribution-rights inventory for 12 coverage domains; mark unresolved rights/claim reviews transparently.
3. **M1.3–M1.4:** Transfer and verify actual EXP-004 private GGUF archive SHA256, then **W1.2:** real desktop-browser AI conversation.
4. **K1.2–K1.4:** Build the legal offline **original text passages**, indexing and browse/search (not just the old 25 draft cards).
5. **K1.5 / W1.4 / W1.7:** Grounded model+library integration and actual web acceptance testing. M2 evaluation may run alongside once real model is available.
6. **After web & library acceptance:** resume M4/M5 Android work, then publication decisions under M6.

**AWS G0.1 billing reconciliation remains a background dependency for future PAID training**, not a reason to stop no-GPU web/library coding. Do not create another paid GPU job until credits are reconciled and model-quality evidence justifies a new one.

See [WEB_FIRST_PLAN.md](WEB_FIRST_PLAN.md) and [EXECUTION_BOARD.md](EXECUTION_BOARD.md). Do not prioritize Android simply because older entries still mention it.
