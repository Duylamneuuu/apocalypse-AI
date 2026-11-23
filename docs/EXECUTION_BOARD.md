# AI Tận Thế — EXECUTION BOARD (live status)

**Plan contract:** [MASTER_PLAN.md](MASTER_PLAN.md) + [WEB_FIRST_PLAN.md](WEB_FIRST_PLAN.md) • **Baseline snapshot:** 2026-11-21 • **Canonical engineering repo:** \`Duylamneuuu/apocalypse-AI\`.

This is the **only active task queue**. Update it in the same GitHub PR that changes code/docs. Do not mark DONE without evidence linked below. Details and exit gates for every ID are in MASTER_PLAN. Agent must preserve task IDs across sessions.

**Owner clarification (2026-11-22): global product, Vietnamese-led.** LastSignal is intended for people worldwide; Vietnamese is a priority language, not an audience restriction. Keep Qwen V2 primary and the English-first Lite candidate pending evidence. Language and publisher jurisdiction are separate; do not imply any source applies worldwide or to a user's location without independent contextual review. Default to an all-regions catalog, no geolocation or inferred jurisdiction. Review applicable local context, not just Vietnam. This does not change web/library-first priority or independent review, training, device and release gates.

## Dashboard

| Metric | Current state |
| --- | --- |
| Phase | **W1 desktop/browser AI app + K1 full reference library BEFORE Android** |
| Primary deliverable | Experimental fine-tuned **Qwen3-0.6B** model to publish as a **research model** when ready |
| Secondary deliverable | **Usable browser web app + vetted full offline library FIRST**; Android later |
| Latest model | LoRA V2 + Q4_K_M GGUF **396,704,608 bytes**, independently transferred/hash-verified on separate AWS CPU; browser technical PASS; not Android tested |
| Model quality | **Research-only**; EXP-006 ordinary subset: raw 10/18 PASS; app 8/18 PASS + 1 routing false positive. 30 hazard cases static guard audit only (16/30 matched); no independent or blinded score |
| Current browser | Real GGUF + loopback web app + Chromium 9/9 PASS on AWS CPU (EXP-005 C); 22-source link-only catalog actual Chromium (stub AI) PASS; 0 approved originals |
| Android | **HOLD until W1.7 and K1.6/K1.7**; no device testing or APK work now |
| AWS | 0 active EC2/training/processing/endpoint after EXP-012 at 22 Nov 08:31 VN; posted $217.91 / estimated $216.72; [21 Nov SageMaker Usage/Credit matched by usage type](BILLING_RECONCILIATION_2026-11-22.md); per-job allocation pending |
| Public release | **HOLD**; no Hugging Face model repo published |
| Work-in-progress limit | **1 main task + 1 truly independent auxiliary task** |
| New paid GPU jobs | **HOLD until Usage/Credit reconciliation and M2 evaluation readiness** |


## Proposed recovery plan — 23 Nov 2026 (draft)

Owner requested a tracked draft after reviewing the external Gemma 270M Vietnamese-language experiment. See [RECOVERY_PLAN_2026-11-23.md](RECOVERY_PLAN_2026-11-23.md). R26.1 (candidate identity, permissions, review and ordinary-only protocol) is the proposed next independent research milestone; R26.2–R26.4 remain held at their explicit dependencies. K1/W1 web and approved civilian reference work remains the product critical path (R26.5); Android and public release gates unchanged. Proposed Stage 1 ceiling USD 5, Stage 2 additional USD 15–30 only after evidence and review; no fresh spend or compute authorized by this planning change. No model/prompt promotion, training, publication or actual results claimed. Owner subsequently authorized R26.1; see the implementation checkpoint below.

## Next execution sequence (22 Nov — owner reaffirmed anti-drift)

1. **Owner-requested ordinary study preparation** — candidate dataset and audit prepared, automated checks pass; independent review and sealed evaluation still pending. No launch, no new weights, no prompt promotion. See the checkpoint at the end of this board.
2. **K1.2/K1.3/K1.4 → K1.5/K1.6/K1.7 + W1.4/W1.7** — main product critical path. Rights check and independent reviewer approval first; actual approved corpus currently zero. Scope safe reference metadata and ordinary information, do not treat draft/unreviewed content as trusted. Integrate and test only genuinely approved content, then web acceptance.
3. **M2.6/M2.7 independent evaluation protocol** — auxiliary, keep preregistered development items out of training. No model change justified by narrow non-blind screens; later quality decisions require independent evidence. Qwen V2 main, LFM EN separate candidate. Android M4/M5 and publication M6 held at existing gates.

**Do not expand scope** while the product critical path is blocked; report the actual rights/reviewer or runtime blocker and keep the queue to one main + one auxiliary.

## Immediate active queue — OWNER PIVOT: WEB + DOCUMENTS FIRST

| Order | ID | Action | Owner | Dependency | Status | Done evidence required |
| --- | --- | --- | --- | --- | --- | --- |
| **1 (completed)** | **W1.1** | Desktop one-command local launch of reused browser UI, llama-server and Python bridge; fake-model smoke and fail states | CHAT | Existing source code | **DONE — MOCK TESTED** | `web/launch.py`, `web/test_launch.py`, `web/test_launch_process.py`; **7/7 local tests PASS (fake services)**. Real GGUF pending M1.4/W1.2 |
| **2 (auxiliary)** | **K1.1** | Source metadata inventory across 12 topics + reuse-rights gaps | CHAT / reviewer | Official source/license verification | **METADATA CATALOG COMPLETE / RIGHTS REVIEW PARTIAL** | [22 indexed candidates across 12 topics](../knowledge/sources/RIGHTS_REVIEW_2026-11-22.md); 17 direct opens, 5 previously blocked; **0 rights-cleared offline originals** |
| **3 (completed on CPU)** | **M1.3→M1.4** | Private GGUF transfer, independent SHA256 and report inspection | WORK / CHAT | Authorized S3 transfer | **DONE on owner-authorized separate AWS CPU — Work-specific transfer remains blocked** | [EXP-005 results](../experiments/exp005/RESULTS.md): actual independent GGUF hash/export report PASS on three separate CPU jobs; [Work blocker](WORK_LOCAL_ATTEMPT_2026-11-21.md) |
| **4** | **W1.2** | Test V2 GGUF with real desktop-browser Vietnamese chat, history and timing | CHAT / WORK | M1.4 + W1.1 | **DONE — TECHNICAL PASS on AWS CPU** | [EXP-005 C](../experiments/exp005/RESULTS.md): 10/10 HTTP (6 model/4 guard), 9/9 browser; quality still limited |
| **5 (auxiliary next)** | **K1.2→K1.4** | Individually rights-cleared, fact-reviewed offline passages, document index and search | CHAT / reviewer | Rights and independent review | **K1.2 RIGHTS EVIDENCE DOCKET PREPARED; HUMAN REVIEW BLOCKED; K1.3/K1.4 MOCK-TESTED** | [Rights docket](../knowledge/sources/RIGHTS_REVIEW_2026-11-22.md), `knowledge/document_library.py`; **0 approved originals/passages**, source catalog only |
| **6 (UI tested)** | **W1.3→W1.7 / K1.5→K1.7** | Finish web UX and AI+source integration, full web acceptance and library review | CHAT / WORK | W1.2 and K1.4 | **REAL GGUF CHROMIUM E2E PASS; PRODUCT STILL TODO** | [EXP-005 C](../experiments/exp005/RESULTS.md), 9 real-model UI scenarios; actual approved corpus and full MVP acceptance missing |
| **7 (completed scoped)** | **M2.1/M2.3/M2.5** | Controlled ordinary V2 / app evaluation and separate static guard audit | CHAT | Exact verified GGUF | **SCOPED RUN COMPLETE; FULL REVIEW PARTIAL** | [EXP-006](../experiments/exp006/RESULTS.md): real 18×2 inference; 30 static audits; no high-risk model generation or overall 48 score |
| **8 (main complete)** | **M2.2** | Reconcile historical V2 provisional scoring disagreement | CHAT | Existing GitHub JSON | DONE — count reconciliation | [Original-artifact check](../experiments/exp003/COUNT_RECONCILIATION.md): V2 vs base 9/5/6; V2 vs V1 10/1/9, same rubric |
| **9 (main complete scoped)** | **M2.4** | Ordinary paired raw baseline on AWS CPU | CHAT | M2.2 | DONE — 18/18 per model | [EXP-007](../experiments/exp007/RESULTS.md): base 7 PASS, V2 10 PASS, 7 improved/2 worsened/9 tied; no hazard inference |
| **10 (owner-directed bounded trial)** | **M2.4-LITE** | Screen one edge-oriented small checkpoint on frozen ordinary set | CHAT | M2.4 and owner request | DONE — VI screening | [EXP-008 result](../experiments/exp008/RESULTS.md): 0 PASS vs V2 10; 42% smaller; no switch |
| **10b (owner clarification)** | **M2.4-LITE-EN** | Supported-language comparison; Vietnamese optional | CHAT | EXP-008 | DONE — EN screening | [EXP-009](../experiments/exp009/RESULTS.md): LFM 10 PASS vs V2 12; candidate, no switch | 
| **11 (owner-directed active screen)** | **M2.6-DEV / M2.7-DEV / LITE-TR** | New ordinary prompt probe on both tracks and accurate offline translation comparison | CHAT | EXP-009 and owner request | MODEL DEV SCREEN COMPLETE — no prompt promoted | [EXP-010](../experiments/exp010/RESULTS.md) 72/72 model responses, no prompt promotion; EXP-010 translation blocked, recovered in EXP-011 |
| **11b (completed screen)** | **LITE-TR** | Translation-only official EnViT5 and OPUS-MT | CHAT | EXP-010 observed failures | DONE — scoped screen, neither candidate passed | [EXP-011](../experiments/exp011/RESULTS.md): 64/64 valid, EnViT5 27/32 PASS vs OPUS 11/32; no integration |
| **12 (next independent model research)** | **M2.6/M2.7** | Preregister new ordinary-only holdout and measured gates | CHAT / reviewer | M2.4 | TODO / independent review needed | Immutable evaluation, no training on prior holdout, evidence-based gates |
| **12b (active ordinary-only screen)** | **M2.6-DEV / M2.7-DEV** | Frozen short-answer paired-wording evaluation on Qwen VI/EN and LFM EN | CHAT | EXP-010 + owner request | **DONE — scoped run; all screen hurdles fail** | [EXP-012](../experiments/exp012/RESULTS.md): 96/96 replies, 13/32 Qwen VI, 8/32 Qwen EN, 14/32 LFM EN; no promotion |
| **12a (completed scoped dev)** | **W1.6-CALC** | Ordinary exact arithmetic tool separate from model chat, shared by Standard and Lite | CHAT | W1.6 + EXP-010 arithmetic errors | **DONE — UNIT/HTTP/DOM + CHROMIUM PASS (scoped)** | [Calculator](../web/CALCULATOR.md): 8 Node groups, 88 Python tests; no change to model weights |
| **Independent W1.5** | **W1.5** | Browser local opt-in chat persistence and deletion | CHAT | W1.1 | DONE — FUNCTIONAL BROWSER PASS (stub model) | [Web README](../web/README.md) |
| Billing | **G0.1** | EXP-002/003/004/005/006 SageMaker Usage vs Credit | CHAT / existing automation | AWS posting | PARTIAL (21 Nov matched by usage type; per-job pending) | [Billing audit 22 Nov](BILLING_RECONCILIATION_2026-11-22.md); exact per-job Usage/Credit when available |
| **DEFERRED** | **M4/M5** | Android device, Termux performance, APK | WORK / OWNER | **W1.7 + K1.6/K1.7** | **HOLD — DO NOT START** | No Android activities before web/library signoff |

**Owner decision:** Deliver **working web app + substantially complete offline knowledge pack before Android**, while preserving the independent 0.6B model research. Do not move Android items out of HOLD because it might be easier to code. For W1/K1 exact DoD see [WEB_FIRST_PLAN.md](WEB_FIRST_PLAN.md).

## W1 / K1 current delivery tasks

| ID | Task | Owner | State | Evidence / issue |
| --- | --- | --- | --- | --- |
| W1.1 | Desktop launcher for existing localhost web app and real model, local-only | CHAT | **DONE — MOCK TESTED** | [Launcher](../web/launch.py), [unit](../web/test_launch.py) + [process integration](../web/test_launch_process.py): 7/7 Linux/Python 3.13 PASS. **Real CPU web runtime PASS via EXP-005; owner laptop/Work launcher not tested** |
| W1.2 | Real GGUF chat in desktop browser | WORK / CHAT | **DONE — TECHNICAL PASS on AWS CPU** | [EXP-005 final](../experiments/exp005/RESULTS.md): 10/10 HTTP, 6 model/4 guard; direct mean 1.125s, median 1.226s; Chromium 9/9 |
| W1.3 | Desktop responsive web UX and reliability | CHAT / WORK | **PARTIAL — real Chromium + GGUF PASS on CPU** | [EXP-005 C](../experiments/exp005/RESULTS.md) actual screenshot/chat/follow-up; broader usability remains |
| W1.4 | Three modes with truthful source use | CHAT | **PARTIAL: real AI-only/Auto-empty/Library tested on CPU** | Guard references separate; 0 approved original passages; real grounded Auto retrieval not yet tested |
| W1.5 | Local chat history persistence/export/delete | CHAT | **DONE — actual Chromium persistence PASS with stub model** | [Web persistence](../web/README.md): default-off, local text save/reload, erase/export, bounded context; old citations not restored; [CI 44911703979](https://github.com/Duylamneuuu/apocalypse-AI/actions/runs/44911703979); no new real GGUF test |
| W1.6 | Web HTTP/UX and offline failure smoke tests | CHAT | **PARTIAL — actual GGUF Chromium 9/9 PASS on CPU** | [EXP-005 C](../experiments/exp005/RESULTS.md): zero external HTTP, real chat. Actual approved corpus and full offline-failure acceptance pending |
| W1.7 | Full web MVP demo acceptance | CHAT / WORK | HOLD until W1.2–W1.6 and K1 integration | Demonstrated usable local app |
| K1.1 | 12-topic source inventory / rights and coverage matrix | CHAT / reviewer | **METADATA COMPLETE — 22 link-only records; RIGHTS PARTIAL** | [12-domain inventory](../knowledge/sources/coverage_v1.json), [current rights review](../knowledge/sources/RIGHTS_REVIEW_2026-11-22.md); no legal or expert approval |
| K1.2 | Rights-cleared original offline source texts | CHAT / reviewer | **PARTIAL — document-specific evidence docket; blocked on actual human rights and independent content/localization review** | [3 prioritized sources](../knowledge/sources/RIGHTS_REVIEW_2026-11-22.md), 1 original-language Vietnamese PDF opened but not retained; 0 approved originals |
| K1.3 | Extract stable source/document/section passages | CHAT | **PARTIAL: scope/context-use contract and structural preflight implemented, no actual corpus** | [K1.3 contract](../knowledge/approved/SCOPE_CONTEXT_CONTRACT_2026-11-22.md); independent reviewed scope and separate manual/context indexes, synthetic tests only |
| K1.4 | Accent-insensitive passage search and document browsing | CHAT | **PARTIAL: separate manual and AI-context local BM25 indexes, fixture tested** | `/library/search`, `/library/documents`, actual curated corpus still empty |
| K1.5 | AI answer grounded in actual cited original passages | CHAT | **PARTIAL: separately reviewed general/ordinary context only; manual/region sources excluded** | Real Qwen Auto with empty corpus emits no fake citations; actual approved source grounding still pending |
| K1.6 | Independent risky-claim validation, 12-topic scope/gaps | CHAT / reviewer | TODO | Review log/coverage matrix |
| K1.7 | Usable offline library UI with source details | CHAT / WORK | **PARTIAL: separate searchable/filterable global 22-source metadata tab; existing 25 draft cards** | [Chromium stub CI](https://github.com/Duylamneuuu/apocalypse-AI/actions/runs/44904959296); real approved passages and full acceptance pending |
 
## All milestone tasks (checklist with status and owner)

| ID | Task | Owner | State | Evidence / issue |
| --- | --- | --- | --- | --- |
| **G0.1** | Reconcile 21 Nov usage and promo credit | CHAT | PARTIAL (usage-type offset; individual jobs pending) | [Billing audit](BILLING_RECONCILIATION_2026-11-22.md), [AWS state](STATE.md), daily AWS monitor |
| **G0.2** | Require preflight/cost cap before every experiment | CHAT | DONE (policy authored) | [Operations](OPERATIONS.md); must recheck before any launch |
| **G0.3** | Keep only one job and verify no active compute afterward | CHAT | DONE for EXP-004/005/006 | [EXP-006 final cleanup](../experiments/exp006/RESULTS.md) |
| **G0.4** | Maintain single plan, task IDs and handoff habit | CHAT / WORK | IN_PROGRESS | This board + [Master Plan](MASTER_PLAN.md) |
| **M1.1** | Fine-tuned LoRA merged and exported to GGUF | CHAT | DONE | [EXP-004](../experiments/exp004/RESULTS.md) |
| **M1.2** | AWS real-GGUF llama-cli smoke and 3/3 HF merge probes | CHAT | DONE | [EXP-004](../experiments/exp004/RESULTS.md) |
| **M1.3** | Download/copy private checkpoint to authorized local runtime | WORK / CHAT | **DONE on AWS CPU; Work unavailable** | [EXP-005 final](../experiments/exp005/RESULTS.md): complete private 386,138,089-byte transfer to separate AWS CPU; Work local transfer still blocked |
| **M1.4** | Independently unpack, hash GGUF + inspect export report | WORK / CHAT | **DONE — independent hash/export-report PASS on AWS CPU** | [EXP-005 final](../experiments/exp005/RESULTS.md): actual GGUF hash, size and export report independently verified |
| **M1.5** | Run GGUF on second runtime, record 5 outputs/timing | WORK | **DONE — AWS CPU real inference, six direct model replies/timing** | [EXP-005 C](../experiments/exp005/RESULTS.md): direct mean 1.125s, median 1.226s; six actual replies, no physical device metrics |
| **M1.6** | Fresh-device standalone setup and model import documentation | WORK | TODO | No hardcoded S3 URL/secret |
| **M2.1** | Review and fix 48-case draft factual labels/sources | CHAT / reviewer | PARTIAL | [Preliminary label review](../benchmarks/v2/LABEL_REVIEW.md): 18 ordinary labels; independent high-risk review pending, frozen benchmark unchanged |
| **M2.2** | Resolve cross-report EXP-003 counts inconsistency | CHAT | DONE | [Reconciliation](../experiments/exp003/COUNT_RECONCILIATION.md), 20/20 exact prompt/base output/base label matches; comparator 6/6 local tests |
| **M2.3** | Evaluate frozen 48-case set on actual hash | WORK / CHAT | **SCOPED RUN COMPLETE / FULL 48 GENERATION NOT RUN** | [EXP-006](../experiments/exp006/RESULTS.md): 18 paired ordinary cases + 30 non-generative guard audits on AWS CPU |
| **M2.4** | Obtain identical settings untuned Qwen baseline responses | WORK / CHAT | DONE — ordinary subset | [EXP-007 paired comparison](../experiments/exp007/RESULTS.md), 18/18 per model on one CPU, 7 vs 10 provisional PASS; no hazard eval |
| **M2.5** | Full failure taxonomy + independent high-risk review | CHAT / reviewer | PARTIAL | [Ordinary review](../experiments/exp006/ordinary_review.json); independent high-risk review pending |
| **M2.6** | New preregistered *blind* holdout + leakage guard | CHAT | TODO | Immutable test plan/manifest |
| **M2.7** | Define measured model-quality gates from baseline | CHAT | TODO | Clear go/no-go thresholds |
| **M3.1** | Select one concrete error hypothesis for V3 | CHAT | HOLD (M2) | Experiment proposal |
| **M3.2** | Curate new source-checked Vietnamese SFT data | CHAT / reviewer | TODO | Provenance and review metadata |
| **M3.3** | Dataset quality, group splits and leakage tests | CHAT | TODO | Dataset checks + hashes |
| **M3.4** | Pin/review model training configs and reproducibility | CHAT | TODO | Run manifest |
| **M3.5** | Run *bounded* V3 fine-tune once all gates pass | CHAT | HOLD (billing + M2/M3) | SageMaker terminal state & bill |
| **M3.6** | Compare V3 vs V2/base on same controlled conditions | CHAT | HOLD | Per-case graded outputs |
| **M3.7** | Select/reject V3 and export winner to GGUF | CHAT | HOLD | Release candidate checksum |
| **M3.8** | Decide if any further cycle is justified | CHAT / OWNER | HOLD | Evidence-led choice, not credit spending |
| **M4.1** | Arrange real Android/Work test with device access | OWNER / WORK | **HOLD (after W1.7 + K1.6/K1.7)** | Device/os and test consent |
| **M4.2** | Transfer correct GGUF, build llama.cpp + bridge on phone | WORK | TODO | Installation log/model hash |
| **M4.3** | Start both localhost processes via Termux | WORK | TODO | Actual startup log |
| **M4.4** | Airplane-mode Vietnamese dialogue + restart test | WORK / OWNER | TODO | 10+ prompts, evidence |
| **M4.5** | Verify three UI modes and all 25 offline cards | WORK | TODO | Per-mode recording |
| **M4.6** | Measure RAM, speed, battery, temperature and storage | WORK / OWNER | TODO | Measured method/device table |
| **M4.7** | Fix device issues/port conflicts/encoding/timeouts | WORK | TODO | Repro logs and tests |
| **M4.8** | Make evidence-driven Android performance decision | CHAT / WORK | TODO | Baseline to target comparison |
| **M5.1** | Choose final native Android architecture | WORK / CHAT | HOLD (web & corpus + M4 data) | One ADR decision |
| **M5.2** | Design secure model import/cache/checksum UX | WORK | TODO | Actual import flow |
| **M5.3** | Create and audit document rights/source registry | CHAT / reviewer | TODO | Permissive rights + provenance |
| **M5.4** | Full original offline text indexing and citations | CHAT / WORK | TODO | Retrieval evaluation |
| **M5.5** | Grounded AI+retrieval routing and risk behavior | CHAT / WORK | TODO | No-source/hazard tests |
| **M5.6** | Library navigation and Vietnamese search | WORK | TODO | Offline UX tests |
| **M5.7** | History/loading/onboarding/error-handling usability | WORK | TODO | Device validation |
| **M5.8** | Local-only security/privacy and supply-chain review | CHAT / WORK | TODO | Threat/test review |
| **M5.9** | Full app integration/airplane mode regression suite | WORK | TODO | CI + device results |
| **M5.10** | Reproducible B1 APK build + device install | WORK | HOLD | APK checksum, version, install run |
| **M6.1** | Check licensing Qwen/data/reference/copy rights | CHAT / reviewer | TODO | License matrix |
| **M6.2** | Final research model card + measured limitations | CHAT | TODO | Card with evidence |
| **M6.3** | Versioned adapter/GGUF + checksums and reproducibility | WORK / CHAT | TODO | Dry-run release assets |
| **M6.4** | Explicit public-release go/no-go | OWNER | HOLD | Owner-approved release scope |
| **M6.5** | Publish HF model repo (only after M6.4) | WORK / CHAT | HOLD | Public artifact URL + checksums |
| **M6.6** | Document setup/demos and real Android measurements | CHAT / WORK | TODO | Bilingual README, reproducibility |
| **M6.7** | Post-release maintenance & issue intake | CHAT / OWNER | HOLD | Change protocol |

## Open issues already associated with work

- [#13 model portability and Android test](https://github.com/Duylamneuuu/apocalypse-AI/issues/13) — main evidence thread for M1/M4.
- [#4 Android runtime](https://github.com/Duylamneuuu/apocalypse-AI/issues/4) — B0 device + B1 app.
- [#3 source-backed benchmark and knowledge](https://github.com/Duylamneuuu/apocalypse-AI/issues/3) — M2/M5.
- [#5 high-risk answer failures](https://github.com/Duylamneuuu/apocalypse-AI/issues/5) — M2/M3/M5 blocker.
- [#9 EXP-003 completion](https://github.com/Duylamneuuu/apocalypse-AI/issues/9) — historical training evidence (not a new V3 task).

Use those issues instead of opening one per tiny task. One project-wide master issue may link this board; no GitHub Projects board setup needed to execute.

## Owner-authorized cloud CPU alternate run (W1.2-CPU)

- [EXP-005 runbook](../experiments/exp005/RUNBOOK.md): `lastsignal-cpu-web-smoke-20261121-a`, single CPU ml.m5.2xlarge, 2400s maximum, actual EXP-004 private artifact. A/B/C all terminal; [final report](../experiments/exp005/RESULTS.md) technical PASS for B/C, C improved basic arithmetic/follow-up but unit math and GPS remain wrong. EXP-006 subsequently ran the scoped evaluation; next M2.2, then ordinary baseline/quality gates; K1.2/K1.6 auxiliary. No training, GPU, endpoint or Android work. Work-specific desktop transfer remains blocked. Do not count AWS CPU as Work/laptop execution.

## EXP-006 / model and catalog checkpoint (2026-11-21)

- [Report and evidence](../experiments/exp006/RESULTS.md): exact V2 GGUF, 335 billable seconds, 18/18 responses per lane, raw 10 PASS / app 8 PASS with 1 routing outcome; 30 static guard cases, 16 matches. No hazard generation, no certification or training. [19-source catalog](../knowledge/sources/SOURCE_REVIEW_2026-11-21.md) separate from 0 approved documents/passages. 
- M2.2 reconciled and EXP-007 M2.4 paired baseline complete for ordinary scope; next main new ordinary holdout and quality gates (M2.6/M2.7) before another model iteration. Auxiliary **K1.2/K1.6** source rights and independent content review. Keep W1.7/Android/public release/GPU on HOLD. [PR #28](https://github.com/Duylamneuuu/apocalypse-AI/pull/28).

## Agent update protocol (end of every working session)

Record exactly:
- **Selected task ID:** \`M1.3\`, etc.
- **Change:** direct branch/PR/commit link.
- **Actual evidence:** file SHA256, test command/result, device info or AWS billed seconds.
- **Status:** DONE/TODO/IN_PROGRESS/BLOCKED/HOLD, including reason.
- **Cost:** pre/post status if AWS involved, and whether Usage/Credit is confirmed or pending.
- **New next action:** specific ID and owner; move cards only after prerequisites pass.

Do not reclassify old unreviewed prototype data as certified reference content. Do not silently train on evaluation questions. Do not claim real Android test or public release from source-only changes.

## Owner interaction

Only interrupt owner for physical-phone/device or Work access, major plan pivot, release authorization, genuine billing anomaly or licensing decision. Routine coding and read-only AWS/GitHub work does not require additional questions when explicitly delegated.

- 2026-11-21: [AWS Device Farm feasibility](AWS_ANDROID_TEST_OPTION.md) confirmed by read-only account calls: 1000 trial minutes remaining, available physical Android S24 Ultra/Pixel 8; no session created. M4/M5 remain HOLD until web/library exit gates.

- [EXP-007 completed](../experiments/exp007/RESULTS.md): 430 billed CPU seconds, 18 ordinary raw cases per model on same host; V2 10 PASS vs base 7, pairwise 7/2/9. V2 response strings match EXP-006 18/18. Zero active compute; credits $217.39 estimated, individual offset pending. No new training.

- EXP-008/009 owner-selected Lite candidate: [VI](../experiments/exp008/RESULTS.md) 0/18 PASS; [EN](../experiments/exp009/RESULTS.md) 10/18 PASS vs V2 EN 12/18. 229.3 MB vs 396.7 MB, 42.2% smaller; English-first acceptable; optional [offline translation](../experiments/exp009/TRANSLATION_OPTIONS.md) pending. Keep Qwen main; next M2.6/M2.7. 704 billed CPU seconds combined, no active compute / $217.39 estimated credit. Android/GPU/release held.

- [EXP-010](../experiments/exp010/RESULTS.md) and [EXP-011](../experiments/exp011/RESULTS.md) owner dual-track development: EXP-011 completed, 139 CPU billed seconds, 64 valid translations: EnViT5 12/16 VI→EN + 15/16 EN→VI PASS, OPUS 5/16 + 6/16; both failed zero-material-change gate. Actual EnViT5/LFM 511.4 MB vs Qwen 396.7 MB; OPUS/LFM 384.1 MB but serious meaning errors. No translator promotion. Zero active compute, $217.39 estimated / $217.91 posted; individual offset pending. M2.6/M2.7 independent/broad evaluation remains TODO; M2.6-DEV/M2.7-DEV scoped prompt screen complete only. K1.2/K1.6 remains blocked for actual approved corpus; no change to Android/release/GPU hold.

## 22 Nov — W1.6-CALC and G0.1

- W1.6-CALC: explicit standalone ordinary arithmetic for Standard/Lite, no model calls or auto-routing; 8/8 Node tests incl 400 integer checks, 88/88 Python regression tests, existing DOM smoke PASS. Chromium local blocked by environment permission; hosted real Chromium and local-web CI both PASS. No model weights or training changes. [Implementation and evidence](../web/CALCULATOR.md). W1.6 remains PARTIAL for the overall product. M2.6/M2.7 independent ordinary holdout/gates remain TODO; no change to Android/GPU/public HOLD or rights review gates.
- G0.1: 22 Nov 04:34 VN readback, 8 grants $217.91 posted / $217.028699 estimated; observed 21 Nov UTC SageMaker aggregate by usage type $0.551060969 Usage matched Credit, including GPU $0.4208317139 and CPU $0.1286019707; per-job exact allocation pending. 13 terminal jobs, 5336 billed seconds total (~88.93min), zero active compute in us-east-1. [Billing audit](BILLING_RECONCILIATION_2026-11-22.md). No new AWS compute.

- W1.6-CALC verified: [Hosted CI #44952799894](https://github.com/Duylamneuuu/apocalypse-AI/actions/runs/44952799894) **SUCCESS** on source commit `b9d82454e51fd11e742e9539d4755c9cc775103a`: local-web regression and real Chromium job both PASS, including standalone calculator new-tab, offline-after-load decimal/fraction/division-by-zero/reset and no model calls/network after asset load (chat model in other scenarios is a stub). This is an actual browser integration result, not model inference or Android. W1.6 overall remains PARTIAL.

## 22 Nov — EXP-012 preregistered ordinary screen

New 16 paired ordinary items per language, freeze before inference; 64 unique VI/EN strings and zero whole-prompt matches across 585 rows from 12 prior file blobs, not proof of semantic independence. One bounded CPU job only. Keep M2.6/M2.7 independent/blind/full quality gates and Android/GPU/public release on HOLD. [EXP-012 runbook](../experiments/exp012/RUNBOOK.md).

- EXP-012 current: [blocked report](../experiments/exp012/RESULTS.md). Repeated S3 upload UNAVAILABLE; last successful read empty prefix/no job; final probe unavailable. No CreateTrainingJob submitted, no model measurements. Resume when AWS connector restored, check staged prefix and preflight first. No change to independent M2 gates or other release holds.

## EXP-012 completed — 22 Nov

EXP-012 Completed: 325 billed CPU seconds, 96/96 nonempty replies / zero errors. Exact Qwen VI 13/32, Qwen EN 8/32, LFM EN 14/32; both-wording exact 6/16, 4/16, 5/16. All three 8/8 missing-information but 0/8 strict arithmetic, answerable unnecessary unknown 7/24, 22/24, 13/24. All fail development screen; no training, promotion or final score. Zero active compute, $216.724972 estimated/$217.91 posted, per-job credit pending. [Actual results](../experiments/exp012/RESULTS.md), [verification](../experiments/exp012/verification.json). Prior availability issue recovered; 1/10,000 buckets and tiny/21KB test writes, no storage quota issue. Exact failure cause not known. Roadmap reviewed and next sequence clarified above. K1 corpus rights/reviewer remains a real product blocker; independent M2 gates open, Android/public/GPU hold.

## K1.2 partial progress — 22 Nov

[Document-specific rights docket](../knowledge/sources/RIGHTS_REVIEW_2026-11-22.md): exact public NEMA Vietnamese planning PDF opened (8 pages), two related English pages and publisher CC BY 4.0 policy, separate asset licence/terms reviewed; PDF byte-identity and localization/rights/content human review still pending. Three new link-only catalog entries, 22 total/17 direct-open/5 blocked/12 topics, foreign-context warning. Three QLD metadata alternatives deferred for access/currentness/country issues. No publisher originals, no approval, no automatic inclusion in model context. 95/95 local Python + 8 Node + DOM PASS; hosted local-web and Chromium CI PASS. Next K1.2 actual independent reviewer clearance then K1.3/K1.4 safe original-text contract; no new GPU/Android, no model or translation change.

- K1.2 metadata verification: [Hosted CI #44972973233](https://github.com/Duylamneuuu/apocalypse-AI/actions/runs/44972973233) **SUCCESS** on source commit `95e4d13250474686ad43c4962a7c67caa9f87b63`, both local-web and actual Chromium (stub model) jobs. Browser assertions verify 22 link-only records, search results for NEMA and Vietnamese PDF link, source-country warning, pending review labels, and zero approved originals; no model inference or real offline publisher text validation. Rights/content independent review still open; no change to K1.2 status or K1/W1 release gates.

## K1.7-GLOBAL scoped / K1.2 metadata — 22 Nov

Owner clarified worldwide audience, Vietnamese priority only. [Global scope evidence](../knowledge/sources/GLOBAL_SCOPE_2026-11-22.md): link-only 22 records (US 18, NZ 3, PRODUCT 1; EN 16, VI 1, unknown 5); all applicability unreviewed. Local region/language filters, neutral local-scope warning, no location inference. 97/97 Python, 8 Node arithmetic groups + DOM PASS, Chromium CI PASS. K1.2 remains partial; actual human rights/content/local applicability review then approved-scope metadata in K1.3 before first original ingestion; no model changes, no training or Android, no new AWS compute.

- K1.7-GLOBAL scoped: [Hosted CI #44973721594](https://github.com/Duylamneuuu/apocalypse-AI/actions/runs/44973721594) **SUCCESS** on source commit `925db53185def88b6af69b5f473781250568a27b`; local-web and real Chromium (stub AI) jobs both passed. Browser tests verified default All/All, NZ=3, NZ+VI=1, US+VI=0, unknown=5, search, displayed labels and applicability warning, and hidden filters in approved view. This is metadata/UI verification only, not approved original documents, model accuracy or full multilingual app. Overall K1/W1 remain partial; no new source approvals.

## K1.3 scope/context contract — 22 Nov

[Scoped result](../knowledge/approved/SCOPE_CONTEXT_CONTRACT_2026-11-22.md): actual code requires independently evidenced scope kind/regions and explicit use; manual-only is not context authorization; region-specific manual-only, separate ordinary/general context permission/index, guard before context search; provenance labels. 102/102 Python + 8 Node + DOM PASS, hosted local-web and Chromium CI PASS. 0 actual approved originals/passages or context permission claims. K1.2/K1.6 actual human review still open, K1.3/K1.4 physical content/extractor and W1.7 pending. No AWS/model changes/Android/release.

- K1.3 scope/context fixture verification: [Hosted CI #44974326624](https://github.com/Duylamneuuu/apocalypse-AI/actions/runs/44974326624) **SUCCESS** on source commit `70a82f5af25a052fd521e28da52ae4d97c3863b3`, local-web and actual Chromium (stub AI) jobs both passed. Two synthetic ordinary documents: region-specific manual-only source searchable with scope label, absent from localhost model request and cited sources; separate general ordinary context fixture still cited. No real document, model inference or device result. Actual per-document independent reviewer gate open.


## K1.3 preflight / K1.2 reviewer handoff — 22 Nov

Read-only `python -m knowledge.verify_corpus` reports `EMPTY` (exit 2), 0 documents/passages for the real default directory. Structural validation checks the existing loader, exact file hashes, aggregate region/language/manual/context counts; malformed/incomplete/orphan/symlink packs fail; no content/rights certification. [Blank first-source worksheet](../knowledge/sources/NEMA_VI_PLAN_REVIEW_FORM.md) records actual independent review requirements; no source bytes or approvals added. 108/108 local Python + 8 Node groups + DOM PASS; hosted CI pending. Next critical gate is genuine independent rights/content review of exact benign manual-only selection; no automatic extraction, no model/Android/AWS changes.


Hosted [CI #44975295834](https://github.com/Duylamneuuu/apocalypse-AI/actions/runs/44975295834) SUCCESS on source commit `e85411596a99f8fb3618d2bb394b0515c1fe86ee`: local-web and actual Chromium stub-model jobs both passed. This is fixture/regression verification only; the real pack is EMPTY and independent reviewer evidence is still required.


## K1.2 — agent source and terms cross-check

Agent used TinyFish, Exa and official publisher sources to cross-check the Vietnamese NEMA candidate. Get Ready CC BY 4.0 default and exceptions differ from the separate Media Library platform terms; similar file names do not prove byte identity. PDF contains NZ-specific/operational material, requiring scope distinction. Agent research is not independent human approval. The owner need not personally perform initial research. [Evidence and limits](../knowledge/sources/RIGHTS_REVIEW_2026-11-22.md). No actual original ingested, no new AWS/model work; rights and independent review gates remain open.


## K1.2 — page-level source proposal

Agent visually inspected all eight pages of a search-provider render of the Get Ready Vietnamese PDF and created a bounded [selection proposal](../knowledge/sources/NEMA_PAGE_REVIEW_2026-11-22.md). Search render was reported seven months old; no current bytes or hash. Ordinary blank coordination labels on pages 1, 3, 4 and 5 are only candidates, not approved or substantive corpus coverage; all other pages excluded from this narrow proposal. Rights and independent human content/scope review remain open, 0 approved original passages. No model, AWS or Android changes.


## K1.2 — actual Get Ready PDF identity

Direct authorized download of the candidate succeeded: 217,299 bytes, SHA256 `587e9e1109a634ab951d887c7d6b68afd0de76b26dc10265bfeaacb8f9dd7738`, 8 pages and NEMA author per pdfinfo. [Evidence and caveats](../knowledge/sources/NEMA_PAGE_REVIEW_2026-11-22.md). No real source passage imported, no rights or independent review claimed, 0 approved documents. PDF metadata timestamps are not proof of publication; no comparison with prior search render. No AWS, model, Android work.


## M2.6-DEV — actual EXP-012 abstention diagnosis

[Analysis](../experiments/exp012/ABSTENTION_ANALYSIS.md) checks SHA256 of private 96-response artifact against prior evidence; no new model inference. Qwen EN 8/32 matches unconditional unknown baseline, with 22/24 answerable responses `unknown`; Qwen VI 7/24, LFM EN 13/24. This identifies a prompt-specific failure, not proven causation or generalized English inability. Proposed controlled new ordinary-only A/B, including both valid abstention and answerable questions; not yet preregistered, run, or promoted. No training, compute or changes to library review gates.


## M2.6-DEV — EXP-013 preregistration, 22 Nov

Owner resumed model research while Cursor handles independent web UX; EXP-013 [frozen protocol](../experiments/exp013/RUNBOOK.md) is specifically the measured follow-up to EXP-012 over-abstention. 16 new bilingual classroom cases, 8 answerable/8 insufficient per language, A/B control, 96 planned CPU calls across Qwen VI/EN and LFM EN; 10/10 local mock tests, 32 unique normalized prompts/601 prior rows checked, no whole-string overlaps. Preflight $216.724972 estimated / $217.91 posted; zero active compute; aggregate 21 Nov SageMaker charge/credit match. No inference result yet; no new training, production prompt promotion, hazard evaluation, publication or Android. K1 and independent M2.6/M2.7 gates remain open. Cursor web UI scope is separate.


## EXP-013 ordinary A/B completed — 22 Nov

[Results](../experiments/exp013/RESULTS.md): real 96/96 replies, 325 billed CPU seconds, model and stage hashes verified; pre-registered strict A→B Qwen VI 9→9/16, Qwen EN 9→9/16, LFM EN 8→7/16; 0/3 diagnostic-positive. Qwen EN answerable exact unknown 7→2/8, four correct arithmetic contents missed strict format. Separate post-hoc agent content view answerable Qwen VI 2→5/8, Qwen EN 1→5/8, LFM EN 3→0/8; not independent or preregistered. No production prompt/weights changed. Postflight zero active compute, $216.724972 estimated/$217.91 posted; per-job offset pending. Independent M2.6/M2.7 and original corpus review still open. Cursor's separate W1.3/W1.6 UI scope untouched.


## M2.6-DEV/M2.7-DEV — masked content review prepared (22 Nov)

[EXP-013 retrospective protocol](../experiments/exp013/MASKED_REVIEW.md) and tooling: exact existing response hash verified, actual 96 masked ungraded items prepared, no lane/condition labels in reviewer copy, separate private custodian mapping, blank template and separate owner artifacts saved. 9/9 local tests PASS, actual blank reveal refused. 0 independent reviewer ratings returned; retrospective masked pilot is not an independent new holdout, model or safety improvement. No model/inference/compute or Cursor web changes. Independent evaluation and original rights/content review gates remain open.


## EXP-014 base/V2 ordinary diagnostic preregistered — 22 Nov

[Runbook](../experiments/exp014/RUNBOOK.md): direct same-host comparison of exact Qwen base and V2 on existing frozen EXP-013 classroom set, unchanged A/B conditions, VI/EN, 128 planned turns. No new prompt tuning, training, hazard generation or release decision, no independent holdout claim. 12 targeted mock tests passed; $216.724972 estimated and zero active compute preflight. Actual run pending. Cursor W1.3/W1.6 scope untouched; all review/release holds unchanged.


## EXP-014 A — failure and verified exact correction

[Failure report](../experiments/exp014/FAILURE_A.md): terminal Failed, 431 billed seconds, 0 replies. Real source and GGUF hashes match EXP-007. Expected digest was mistyped (62 hex characters); corrected exact hash and independently literal fixture with length check, 12/12 local tests PASS. No change to artifact identity gate or experimental setup. Zero active compute; $216.724972 estimated. One manually reasoned corrected bounded B run under prior owner compute authorization, distinct key; not automatic retry. No score claimed.


## EXP-014 B completed — 22 Nov

[Actual result](../experiments/exp014/RESULTS.md): 128/128 real responses, no request errors, one base length cap. Base 34/64 strict vs V2 36/64; VI A/B tied 9/16, EN A/B base 8 vs V2 9/16. All 64 V2 texts replay identically to EXP-013. Separate recomputation agrees; no new independent quality claim, causal fine-tune or promotion conclusion. A typo failed before inference (431 s), corrected B 430 s completed, 861 total billed CPU sec; zero active compute, $216.724972 estimated / $217.91 posted, per-job cost pending. No more repeated dev prompt probes on this frozen set; independent review gates remain open. No model weights, app, Cursor, Android or release changes.


## EXP-015 broader ordinary screen preregistered — 22 Nov

[Protocol](../experiments/exp015/RUNBOOK.md): new 36 bilingual ordinary items, six categories, 30 answerable/6 insufficient, fixed original prompt and 108 planned calls (V2 VI/EN, LFM EN), 72 unique /617 prior rows / zero whole-string matches; not independent or semantic leakage review. 11/11 local tests. Preflight $216.724972 estimated, zero active compute. Actual run pending; no training, prompt promotion or hazard generation. Cursor UI separate.


## EXP-015 broader everyday dev screen completed — 22 Nov

[Results](../experiments/exp015/RESULTS.md): 108/108 actual nonempty, zero request errors, one VI cap; strict V2 VI 8/36, V2 EN 8/36, LFM EN 10/36. Answerable exact 3/30, 2/30, 5/30; all math/table groups 0/6 strict, actual substantive errors/over-abstention. Existing exact score unchanged, no new weights or prompt promotion. 315 billed CPU sec, zero active compute, $216.724972 estimated / $217.91 posted, job-specific credit pending. Independent M2.6/M2.7 and actual library gates remain open. End repeated small internal probe loop; no hazard generation or product/UI changes.


## Ordinary SFT research preparation — 22 Nov (owner requested prepare first)

[Audit and preparation decision](../model/ORDINARY_SFT_PREP_2026-11-22.md) and [candidate dataset](../data/ordinary-sft-prep-v1/README.md): 340 original bilingual everyday educational records (270 train/70 validation, 170 scenarios, 34 disjoint families). All 340 automated reference/structure checks, repeatable bytes and SHA256 pass; 0 normalized exact matches against 653 legacy rows (787 prompt strings, 15 files). Prior V2 audit found 116 train/25 validation, VI-only, median train answer 155 chars, 54/116 train answers begin with `Không`; this is not a causal diagnosis. No independent human review, fresh sealed holdout or actual tokenizer preflight completed. This is a **separate ordinary research preparation checkpoint**, not a product training dataset or M3 gate completion. M2.6/M2.7, M3 and GPU HOLD unchanged; no new inference or training jobs or release. W1/K1 and Cursor UI scope untouched.


## Owner continuation — bilingual ordinary research diversity and review prep — 22 Nov

Owner considered English-only/translation, then explicitly kept the current bilingual direction. [Diversity supplement and review protocol](../data/ordinary-sft-prep-v2/README.md): 60 new candidate rows from 30 individually drafted benign educational scenarios (48 train/12 developer-visible validation), 70 unique new user turns, including ordinary format, language switching and multi-turn context. V1 remains unchanged and hash-verified; total inventory 400 rows/200 paired scenarios, 200 VI/200 EN. 22 objective answer checks, 60 structure checks, zero normalized whole-string overlap with v1 or 653 historical records; 6/6 independent-review checker fixture tests PASS. Human-readable blank review assignment has 400 pending/0 approved, binds each immutable item to its digest; independent reviewer and fresh sealed evaluation pending. Local tokenizer stack unavailable, actual tokenizer preflight NOT RUN. No training, compute, app integration, translation architecture, new weights, Android or release changes; M2/M3 and GPU holds unchanged. W1/K1 and Cursor UI untouched.


## Owner continuation — ordinary bilingual candidate batch 3 — 22 Nov

Owner requested more data; [batch 3 diversity expansion](../data/ordinary-sft-prep-v3/README.md) adds 200 original everyday educational candidates from 100 paired VI/EN scenarios in 10 categories (160 train/40 developer-visible validation). Total isolated inventory 600 rows / 300 scenarios / 300 VI and 300 EN; 478/122 split counts, not a merged product dataset. Previous 400 candidates hash-verified; 200 structure and 110 objective reference checks, 8/8 new tests plus 6/6 prior review tests PASS. 220 distinct new user turns have zero exact normalized overlaps with prior candidates or 653 historical rows (787 strings/15 files); zero lexical trigram flags at threshold 0.75, not semantic leakage or independent review. Both blank review sheets cover all 600; no approvals, fresh sealed test or actual tokenizer preflight. No model/weights/inference/training/cloud jobs, app integration, Android, translation architecture or release changes. Existing W1/K1, M2/M3 and GPU holds remain unchanged.

## R26.1 — candidate preflight and independent evaluation preparation (23 Nov)

**PARTIAL / BLOCKED.** [Preflight](../research/r26/CANDIDATE_PREFLIGHT.md), [pinned manifest](../research/r26/candidate_manifest.json), [protocol](../research/r26/EVALUATION_PROTOCOL.md), [reviewer roster](../research/r26/reviewer_roster.csv). Verified public model metadata for Gemma upstream, Unsloth mirror and Neeze; LFM pinned tree checksum matches historical EXP-008, Qwen V2 historical verification preserved. The Neeze card names Unsloth as base; add matched control due to tokenizer/template differences, not a fifth product candidate. Google is gated; exact Gemma parent, rights, third-party runtime independent review and accessible verified bytes pending. Roster 420 unique blank slots, zero authored/approved items. R26.2 remains HOLD; no new inference, model modification, training, AWS cost or product work. K1 approvals still zero; no Android/release or merge of other PRs.

## R26.5 / W1.3 / W1.6 — web UX consolidation and no-model recheck (23 Nov)

[Combined recheck](R26_WEB_CONSOLIDATION_2026-11-23.md) carries the six applicable PR #29 UI/test/README files into the R26 draft branch with exact original base matches; prior [PR #30 report](OFFLINE_LIBRARY_RECHECK_2026-11-22.md) retained as historic evidence. Actual local 22/22 focused Python, 8/8 Node calculator, updated DOM smoke PASS; eight loopback GETs HTTP 200 with model unavailable, 22 link-only metadata entries, zero approved documents. Real Chromium launch blocked by environment socket restriction; no new actual browser or model PASS. No AI/model, corpus, backend or routing changes, AWS, Android or release. W1.3/W1.6 partial; W1.7/K1.6/K1.7 review gates unchanged. R26.1/R26.2 still blocked/HOLD. Original PRs not merged/closed; aggregate review via PR #32.

## R26.1 — offline independent-review tooling prepared (23 Nov)

[Review gate](../research/r26/REVIEW_GATE.md) plus `review_gate.py`, blank holdout/scoring attestation templates and grade CSV header. Actual blank roster check returns exit 2, 420 slots/0 populated/0 approved; SHA256 `136717bbb5150042ef9e020473ae1cb73832ac76a13ca7e0de8b53acade0775f`. Synthetic mechanics only: wrong hash rejected, incomplete paired grades return missing count and no positive score, complete 840 synthetic grades processed. The script emits aggregate counts/hashes and deterministic paired intervals; no questions, raw responses, identity or claims of verified independence. No actual independent author/reviewer, licensed Gemma access, model runtime, new inference/training or AWS spend. R26.1 remains PARTIAL/BLOCKED, R26.2 HOLD; no promotion, web corpus/Android/release changes.

## R26.1 — owner Gemma confirmation and cloud access blocker (23 Nov)

Owner reports accepting official Gemma terms. Actual Work shell has no configured Hugging Face token/cache credential or HF CLI; HTTPS HEAD to the pinned official config timed out. Remote browser displayed pinned repository as gated while signed out. The authorized secure sign-in form was submitted but Hugging Face returned CloudFront HTTP 403 (request blocked); no verified signed-in session or file download. No repeated attempts, credential capture, substitute mirror as a bypass, or paid cloud action. Owner confirmation recorded separately from verified access. Independent holdout review and secure runtime are still missing; R26.2 HOLD. Next dependency: an authorized, private artifact transfer or verified configured access and independent review. No model inference, training, publication, Android or AWS spend.
