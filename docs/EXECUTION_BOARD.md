# AI Tận Thế — EXECUTION BOARD (live status)

**Plan contract:** [MASTER_PLAN.md](MASTER_PLAN.md) • **Baseline snapshot:** 2026-11-21 • **Canonical engineering repo:** \`Duylamneuuu/apocalypse-AI\`.

This is the **only active task queue**. Update it in the same GitHub PR that changes code/docs. Do not mark DONE without evidence linked below. Details and exit gates for every ID are in MASTER_PLAN. Agent must preserve task IDs across sessions.

## Dashboard

| Metric | Current state |
| --- | --- |
| Phase | **M1 portability / M2 evaluation preparation** |
| Primary deliverable | Experimental fine-tuned **Qwen3-0.6B** model to publish as a **research model** when ready |
| Secondary deliverable | Real **offline Android app** using this model with source-backed local library |
| Latest model | LoRA V2 + Q4_K_M GGUF **396,704,608 bytes**, checksum documented, AWS smoke PASS, **not** independently transferred or Android tested |
| Model quality | **Research-only / hazardous factual failures**; no expert-reviewed score, no blinded holdout |
| Current mobile | Termux/HTML/bridge scaffold; not real-device tested, no APK |
| AWS | 0 active GPU/endpoint at last 2026-11-21 observation; posted $217.91 / estimated $217.76; **21 Nov EXP-002/003/004 credit offset pending** |
| Public release | **HOLD**; no Hugging Face model repo published |
| Work-in-progress limit | **1 main task + 1 truly independent auxiliary task** |
| New paid GPU jobs | **HOLD until Usage/Credit reconciliation and M2 evaluation readiness** |

## Immediate active queue (keep this short)

| Order | ID | Action | Owner | Dependency | Status | Done evidence required |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | **G0.1** | Check EXP-002/003/004 Billing Usage vs Credit (do not guess) | CHAT / existing automation | AWS Cost Explorer posting | **BLOCKED: provider lag** | Date-scoped Usage/Credit lines, link state snapshot |
| 2 | **M1.3** | Get **private S3 EXP-004 model.tar.gz** into authorized local/Work runtime | WORK / CHAT when accessible | File transfer tool | **BLOCKED: model transfer not yet demonstrated** | Full file accessible privately, no secret URL in Git |
| 3 | **M1.4** | Independently unpack + compare actual GGUF SHA256 and \`export_report.json\` | WORK / CHAT | M1.3 | TODO | SHA256 + manifest + script output |
| Auxiliary | **M2.2** | Reconcile contradictory 9/5/6 vs 10/1/9 EXP-003 grade counts | CHAT | Existing GitHub JSON | TODO (parallel allowed) | One script-explained rating + errata |
| Next | **M2.1** | Review priority critical claims in 48-case posttraining benchmark | CHAT / reviewer | Existing dataset | TODO (parallel allowed) | Per-row reviewed sources + ambiguity notes |
| After M1.4 | **M1.5** | Test verified GGUF locally in second runtime | WORK | M1.4 | TODO | Actual inference logs and timing |
| After M1.5 | **M2.3** | Run 48 new prompts against actual GGUF | WORK / CHAT | M1.5, reviewed labels | TODO | 48 raw outputs + model hash |

**If transfer is blocked:** investigate exactly the missing connector/runtime permission, put it in the handoff, and use M2.2 / M2.1 as parallel items; **do not replace this with a new GPU training experiment**.

## All milestone tasks (checklist with status and owner)

| ID | Task | Owner | State | Evidence / issue |
| --- | --- | --- | --- | --- |
| **G0.1** | Reconcile 21 Nov GPU usage and promo credit | CHAT | BLOCKED (billing delay) | [AWS state](STATE.md), daily AWS monitor |
| **G0.2** | Require preflight/cost cap before every experiment | CHAT | DONE (policy authored) | [Operations](OPERATIONS.md); must recheck before any launch |
| **G0.3** | Keep only one GPU job and verify no active compute afterward | CHAT | DONE for EXP-004 | [EXP-004](../experiments/exp004/RESULTS.md) |
| **G0.4** | Maintain single plan, task IDs and handoff habit | CHAT / WORK | IN_PROGRESS | This board + [Master Plan](MASTER_PLAN.md) |
| **M1.1** | Fine-tuned LoRA merged and exported to GGUF | CHAT | DONE | [EXP-004](../experiments/exp004/RESULTS.md) |
| **M1.2** | AWS real-GGUF llama-cli smoke and 3/3 HF merge probes | CHAT | DONE | [EXP-004](../experiments/exp004/RESULTS.md) |
| **M1.3** | Download/copy private checkpoint to authorized local runtime | WORK / CHAT | BLOCKED | [Issue #13](https://github.com/Duylamneuuu/apocalypse-AI/issues/13) |
| **M1.4** | Independently unpack, hash GGUF + inspect export report | WORK / CHAT | TODO | SHA256 from [manifest](../model/EXP004_CHECKPOINT.md) |
| **M1.5** | Run GGUF on second runtime, record 5 outputs/timing | WORK | TODO | Log + exact commands |
| **M1.6** | Fresh-device standalone setup and model import documentation | WORK | TODO | No hardcoded S3 URL/secret |
| **M2.1** | Review and fix 48-case draft factual labels/sources | CHAT / reviewer | TODO | [V2 cases](../benchmarks/v2/posttraining_48.jsonl) |
| **M2.2** | Resolve cross-report EXP-003 counts inconsistency | CHAT | TODO | Raw JSON and comparison script |
| **M2.3** | Run 48 cases using actual model hash on localhost | WORK / CHAT | TODO | [Runner](../benchmarks/v2/run_local.py) |
| **M2.4** | Obtain identical settings untuned Qwen baseline responses | WORK / CHAT | TODO | Paired raw outputs |
| **M2.5** | Full failure taxonomy + independent high-risk review | CHAT / reviewer | TODO | Source-reviewed case report |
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
| **M4.1** | Arrange real Android/Work test with device access | OWNER / WORK | BLOCKED (device access) | Device/os and test consent |
| **M4.2** | Transfer correct GGUF, build llama.cpp + bridge on phone | WORK | TODO | Installation log/model hash |
| **M4.3** | Start both localhost processes via Termux | WORK | TODO | Actual startup log |
| **M4.4** | Airplane-mode Vietnamese dialogue + restart test | WORK / OWNER | TODO | 10+ prompts, evidence |
| **M4.5** | Verify three UI modes and all 25 offline cards | WORK | TODO | Per-mode recording |
| **M4.6** | Measure RAM, speed, battery, temperature and storage | WORK / OWNER | TODO | Measured method/device table |
| **M4.7** | Fix device issues/port conflicts/encoding/timeouts | WORK | TODO | Repro logs and tests |
| **M4.8** | Make evidence-driven Android performance decision | CHAT / WORK | TODO | Baseline to target comparison |
| **M5.1** | Choose final native Android architecture | WORK / CHAT | HOLD (M4 data) | One ADR decision |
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
