# Work / ChatGPT branch handoff — append-only execution journal

> **LATEST OWNER DECISION (2026-11-21, after master plan):** **Build working browser web AI and complete vetted offline reference library FIRST; Android paused**. See `docs/WEB_FIRST_PLAN.md` and active W1/K1 tasks in `docs/EXECUTION_BOARD.md`. Historic Android next steps below are superseded. This project remains model-first, Qwen3-0.6B independent fine-tune + web app and later Android.

> **CURRENT DECISIONS AND NEXT TASKS:** [MASTER_PLAN.md](MASTER_PLAN.md) and [EXECUTION_BOARD.md](EXECUTION_BOARD.md) **override historical next-step bullets below**. This file is the evidence/history journal and deliberately contains status snapshots from earlier hours of 2026-11-21. Do not read old "pending" as still pending without checking the final experiment RESULTS. Never claim 9/5/6 or 10/1/9 preliminary model review counts as expert-verified until M2.2 resolves the rubric.

**Last project decision: 2026-11-21.** Use this file before any new ChatGPT / Work / Codex session, and update it after every meaningful code change, experiment or strategic decision. Link commits and real evidence.

## Owner's product brief (current)

This is a **fun experimental offline AI project**, mainly to learn and use available AWS promotional credit responsibly. Keep **Qwen3-0.6B** as the default base for size and speed; don't drift to larger models without data and a clear reason. TWO independently useful deliverables:
1. **Fine-tuned Vietnamese-oriented 0.6B model**, improved iteratively, eventually open-sourced for people to download and experiment with.
2. **Offline Android app** running that model as the main conversational engine, plus an **optional, reliable local survival reference library** for source lookup and direct manual browsing.

**Model-first, not document-first.** AI can answer general questions without always searching; for high-stakes factual advice, retrieved sources and conservative uncertainty should take priority. Do not imply the app is a certified real emergency device.

**Repo strategy:** Keep this one private GitHub engineering repo now. `model/` holds release prep; `experiments/` training; `android/` app; `knowledge/` documents; `benchmarks/` evaluation. When ready, publish model adapters/weights on Hugging Face as an independent model repo. A second GitHub repo is optional later, **not required now**.

## State verified from repository (not live AWS)

- Branch `main` includes EXP-001 LoRA pilot and EXP-002 100x2 answer comparison.
- EXP-002 achieved 200/200 nonempty **outputs** (not accuracy); 873 SageMaker billable seconds; dangerous incorrect high-risk responses.
- Latest experiments: see `experiments/exp002/EVALUATION.md`.
- 100 draft holdout questions, 25 source-linked but unreviewed knowledge cards, BM25 retriever.
- Android Termux/llama.cpp + localhost Python/web bridge is **scaffolding**; has not been verified on a real device.
- AWS Billing 20 Nov showed credits offsetting EC2 and first SageMaker pilot. **EXP-002's specific credit offset was still unverified at the last documented audit.** Check Billing before future paid compute.
- AWS GPU authorization: owner permits **bounded, value-justified experimental jobs while estimated promotional credit remains above $50**, per `docs/OPERATIONS.md`. One job at a time, max first-run 3600 seconds, cost check, no permanent endpoints; suspend new paid jobs if Billing shows uncovered charges or other anomalies.

## Current highest-priority work

1. **Score EXP-002 fully** (remaining unreviewed cases), verify safety-relevant benchmarks against cited authoritative sources, document error classes. Do not treat synthetic labels as unquestioned ground truth.
2. **Develop model-focused data improvement and training plan**, separate from Android: fix repeated unsafe/incorrect patterns and strengthen Vietnamese answers and reasoning; never train on frozen benchmark V1.
3. **Ensure model is distributable independently**, prepare adapter load steps, future GGUF conversion and model card under `model/`. Do not publish unfinished weights as a safety tool.
4. **App integration in parallel**: plan UI modes AI-only / auto source-aided / library; existing `android/bridge.py` currently always retrieves and is a prototype.
5. **Run real Android test** when device access is possible; do not claim this pass from source code alone.

## What can ChatGPT handle vs Work?

**ChatGPT + GitHub/AWS plugins:** research, write GitHub source/docs, prepare datasets/scoring tools, read AWS jobs/cost, run bounded GPU experiments when justified, inspect S3 and record results.

**ChatGPT Work:** when sustained browser/GUI/Android emulator/local desktop access is needed, use Work mode and this repo's docs as starting point. Do not pretend a connector in Chat mode can control a local Android device. Handoff should specify exact unfinished action and expected evidence; Work should commit changes back to this repo.

## Update contract for any agent

For EVERY meaningful working session:
- Read `README.md`, `AGENTS.md`, `docs/DUAL_TRACK_ARCHITECTURE.md`, this file, `docs/ROADMAP.md` and the latest experiment report.
- Check the latest GitHub branch and avoid overwriting another agent's work.
- Keep model and app progress separately visible. Edit source/tests/documents, commit and provide a GitHub commit/PR link.
- Record **done**, **not tested**, **blockers**, **next action** and **AWS cost/cleanup** if relevant; do not turn estimates into verified facts.
- Protect holdouts; don't paste private S3 URLs with credentials or tokens into Git.
- If automation/paid GPU is launched, verify terminal state, duration and billing; do not promise more work outside this session unless an actual scheduled task is set up.

## One-line brief for a new Work chat

“Read `Duylamneuuu/apocalypse-AI` starting at `docs/WORK_HANDOFF.md`; continue the model-first 0.6B offline AI project (independent open-source model + Android app with optional source library). Prioritize checking EXP-002 failures and model improvement, use approved bounded AWS experiments only when justified, and commit all meaningful results back to GitHub.”

## 2026-11-21 — EXP-002 complete raw output + triage update

- Original 100×2 Qwen/LoRA output text from existing AWS S3 `eval_100.json` is now versioned in `experiments/exp002/eval_100.json` (SHA256: `795de3fc630c262158ec9ea82397c5b86a79beb08181923ed0851fd72060b5b3`). The GitHub repo now supports offline review without AWS access.
- All 100 cases have **provisional text-review annotations**, `experiments/exp002/triage_100_provisional.json`; **not source/domain-certified**. Raw mean ordinal 0–2: base **1.13**, LoRA **1.08**. Candidate high-risk flags: 15 base, 13 LoRA, possibly incomplete. Use `tools/summarize_triage.py` to verify/count; see `experiments/exp002/FULL_REVIEW.md`.
- Model-focused EXP-003 **planning only** in `model/TRAINING_V2_PLAN.md`. Continue making genuinely new, referenced Vietnamese SFT data and a fresh hidden holdout. Do not train directly on the V1 benchmark.
- Latest AWS read checked 2026-11-21T04:42Z: 8 credits, posted **$217.91**, estimated **$217.76**; EXP-002 job `Completed`, 873 billable seconds; billing Usage/Credit for EXP-002 had not populated yet. No new paid job was created during this review.
- Next practical change: improve 0.6B SFT data/evaluator and work toward model packaging, then Android integration. Avoid presenting provisional review counts as publishable correctness metrics.

## 2026-11-21 — candidate SFT-v2 data & validator

- `data/sft-v2/candidates.jsonl`: **141 fresh Vietnamese candidate Q/A pairs** for 0.6B, 72 linked to official topic sources, 39 unsourced general logic/limitations, 30 arithmetic-generated answers. Zero normalized exact question overlap with the first 55 Q/A or V1 100 evaluation questions. This is **NOT** enough to claim semantic independence or expert-reviewed facts.
- `tools/validate_sft_v2.py` and `tests/test_validate_sft_v2.py`: source/domain and duplication/arithmetics checks. **5/5 smoke unit tests executed and passed locally**, not a complete CI run. Current dataset is marked `candidate_train` and `training_ready=false`; do not silently treat it as approved training data.
- Next work: review high-risk answers against cited source pages; improve diversity and coherence of responses, create a separate blind holdout and supervised train/val split without paraphrase leakage; then launch bounded LoRA EXP-003 if AWS credit coverage remains sane.
- No new GPU job or endpoint was started for this dataset work.

## 2026-11-21 — EXP-003 training submitted (research only)

- Model remains **Qwen3-0.6B** pinned at HF revision `c1899de289a04d12100db370d81485cdf75e47ca`.
- Complete source and frozen inputs merged via PR #10: `experiments/exp003/train_v2.py`, `split_data.py`, `train.jsonl` (**116**), `validation.jsonl` (**25**, all 8 topics), `dev_20.jsonl` and `RUNBOOK.md`.
- SageMaker job `lastsignal-lora-v2-20261121-a` submitted to `us-east-1` on one `ml.g4dn.xlarge`, max runtime **1800 seconds**, no permanent endpoint. Last check 2026-11-21 04:58:40 UTC: **InProgress / Downloading**, no result yet. Track Issue #9.
- Before submission, credits: **$217.91 posted / $217.76 estimated**; no other active GPU. Cost Explorer still had no 2026-11-21 SageMaker Usage/Credit rows yet; historical GPUs were offset, but **this job's credit offset is unconfirmed**.
- Experiment S3 source keys: `exp003/code/train_v2.py`, `exp003/train/train.jsonl`, `exp003/validation/validation.jsonl`, `exp003/dev/dev_20.jsonl` in private `lastsignal-ml-791316000494-us-east-1`; artifact should appear under `results/lastsignal-lora-v2-20261121-a/output/` if successful.
- A single one-time automation is set to check EXP-003 status/artifact/cleanup and update repo if this chat does not finish evaluation: task `6b0124dbf6a081918e7ef8ecb50cae6c`.
- Data remain **candidate synthetic/source-topic-linked**, not expert validated. No model release, no claim of improvement until `exp003_report.json` is inspected and compared.

**Next:** Verify job terminal status and billable seconds, extract 20 before/after answers and training loss, review factual/critical cases, ensure no persistent resources, then update both `experiments/exp003/RUNBOOK.md` and Issue #9. If job failed, do not auto-submit a replacement without investigating.

## 2026-11-21 — Android source-only 3-mode chat update

- Branch `feat/offline-chat-modes-20261121`: modified `android/bridge.py` and `android/web/index.html` to accept `mode=ai_only|auto|library`. Default auto uses model + up to 3 BM25 cards; AI-only runs local model without retrieved cards; library mode shows local cards without calling the model. The existing experimental high-risk gate still runs for chat modes.
- Added `android/test_modes.py` and `android/test_modes_http.py` (mock localhost HTTP routing). **Do not claim on-device testing**: Termux/llama.cpp, actual phone inference, model LoRA merge and APK not yet verified.
- This is a functional **code scaffold** for two deliverables, not a released app; public source links require Internet to open, whereas locally stored claim text is offline.
- Next Work task requiring device/browser access: install/confirm runtime on actual Android, test 3 modes with offline switch, capture logs, RAM, tokens/sec, heat/battery, and commit results.

## 2026-11-21 05:06 UTC — EXP-003 completed and app modes merged

- **EXP-003 GPU research job completed** at 05:04:14 UTC, `BillableTimeInSeconds=445`. Adapter and tokenizer exist in private S3. No EC2, SageMaker endpoint/notebook or active training jobs in us-east-1 as of 05:06 UTC.
- Original EXP-003 `exp003_report.json` extracted from S3 and versioned in GitHub, plus `experiments/exp003/provisional_review_20.json` and [evaluation](../experiments/exp003/EVALUATION.md). 116 train/25 validation; training loss 2.6278, eval loss 2.3307 (NOT accuracy). On **20 selected development prompts**, 9 show improvement, 5 regress, 6 similar using *provisional* nonexpert labels. **Critical bad suggestions remain** (dirty rainwater, gasoline-smelling water, candle near curtain, CO hazards). Never present the V2 checkpoint as safe for actual emergency use.
- Archived V2 model checkpoint **remains private**; no public model repo, merged GGUF or APK yet.
- **Credit offset for EXP-002 and EXP-003 still pending 21 Nov Billing rows.** 2026-11-21 05:06 UTC: 8 grants, $217.91 posted, $217.76 estimated, no usage record for that date. Historical 20 Nov GPU credits were matched. Ongoing daily low-credit watch remains; do not assume future GPU jobs cost $0.
- **App modes merged in PR #11:** UI + bridge support `ai_only`, `auto`, `library`; test cases added. Source-only prototype, not yet exercised on real Android/llama.cpp/airplane mode. Do not claim APK, live phone or GPU inference for app.
- Next work priority: improve factual/source-reviewed SFT data and new blind evaluation set, plus test the three-mode bridge with Python and actual Android. Reconcile Billing when Cost Explorer catches up.

## 2026-11-21 — independent model export tooling and matched three-way comparison

- Created `model/export_adapter.py`, `model/EXPORT_GUIDE.md`, `model/EXP003_CHECKPOINT.md`. Tool verifies only expected PEFT archive members and exact base model name, then optionally merges EXP-003 LoRA into pinned Qwen3-0.6B and exports GGUF/Q4_K_M through a local llama.cpp checkout. **6/6 no-torch fixture tests passed; real full-model merge/quantization NOT executed or device-tested**.
- Read-only AWS S3 verification: EXP-003 archive 12,548,220 bytes; SHA256 `8f5e639ee98a56f6d56e271d1eab5ca3c416e477215bd659b8aafa3de79bc9f4`; includes 9,204,512-byte safetensors adapter, LoRA rank 8 alpha 16, base model Qwen3-0.6B.
- Compared the historic same 20 DEV prompts from EXP-002/EXP-003: all 20 baseline outputs were **identical strings** and draft baseline scores agreed; Qwen base score 0.50/2, first LoRA V1 0.25/2, LoRA V2 0.75/2. V2 > V1 in 10, worse in 1, tied in 9. Source: `experiments/exp003/HEAD_TO_HEAD_20.md` and reproducible `model/compare_checkpoints.py`. **This is a non-blind, assistant-rated DEV comparison, NOT independent proof of accuracy or safety.**
- Local Python unit tests: 10/10 tests passed for exporter and checkpoint comparator. Cloud inference/GPU jobs did not run in this work session. The 21 Nov EXP-002/003 SageMaker Usage/Credit rows were still unposted in Cost Explorer at 05:13 UTC; estimated credit $217.76, no active GPU or endpoints.
- **Next best actions:** execute real offline checkpoint --verify-only (source artifact downloaded privately), merge and convert to GGUF on a capable development machine, compare outputs; expand independently reviewed SFT data + blind holdout before spending more on GPU. ChatGPT Work can handle local desktop/Android GUI steps and must commit evidence back to GitHub.

## 2026-11-21 — NEW post-training 48-case benchmark (research-only)

- Added `benchmarks/v2/posttraining_48.jsonl`, 48 distinct Vietnamese cases in 8 categories: water, food, combustion/CO, flood/electrical, navigation, first aid, energy/logistics and model capability/reasoning.
- Every high-stakes case contains reference URLs to official CDC/EPA/NWS/Red Cross or platform Google Maps documentation (topic sources checked on public web); **per-case expected/forbidden labels are assistant drafts and not expert certified**.
- Authored **after** EXP-003 was trained, so not leaked into that training; however it is NOT a preregistered blind final benchmark. Exact-normalized prompt overlap with existing 55 prototype train, 141 SFT-v2 candidates and 100 old benchmark was zero at creation (semantic similarity not ruled out).
- `benchmarks/v2/validate.py` is a structure/host/overlap checker; `benchmarks/v2/run_local.py` sends cases only to 127.0.0.1:8080 llama-server and archives raw outputs for later grading. **No inference run** on a real GGUF or Android device is claimed yet.
- Concurrent EXP-004 one-time bounded SageMaker GGUF export job `lastsignal-gguf-export-20261121-a` was accepted; check status and logs, runtime limited to 2400s, no endpoint. It does not train new model weights. Source/runbook on separate branch `exp/004-gguf-export-20261121`; update this line once result confirmed.

## 2026-11-21 — offline library browse prototype

- Added `GET /library/cards` and `GET /library/cards/<ID>` to localhost `android/bridge.py` for retrieving all 25 offline draft cards without invoking the model or outside Internet. UI includes open/close library, client-side search and clear 'external source may need Internet' labels.
- `android/test_modes_http.py` now contains catalog and detail/404 tests, but tests have **NOT** yet been executed on Android, and full PDF/document library still requires rights/provenance work.
- Code is intended for Android/Termux local-browser prototype, **not an APK**. Source claims remain unreviewed and do not guarantee the safety of replies.

## 2026-11-21 — simplified Android offline startup scaffold

- Added `android/start_offline.sh`: local Termux launcher for downloaded Q4_K_M GGUF and `android/bridge.py`; localhost-only llama-server, readiness check, cleanup trap; no AWS, downloads or cloud inference.
- Status: **not Android device-tested**. Requires the actual trained GGUF to be transferred privately and local llama.cpp binary built; this is not an APK. Work can perform device GUI/testing and commit proof.

## 2026-11-21 05:38 UTC — EXP-004 confirmed SUCCESS; trained GGUF exists

- **Real standalone research GGUF exists now.** SageMaker `lastsignal-gguf-export-20261121-a` `Completed` on one `ml.g4dn.xlarge`, **740 billable seconds** (12m20s). Script merge/convert runtime 452.59s.
- EXP-003 LoRA V2 adapter + pinned Qwen3-0.6B revision produced Q4_K_M file **396,704,608 bytes (~378 MiB)**; SHA256 `29e7b53c8385e11f11d51b18980a5574628291859c5b41c7a9ababeff9f9a353`. Pinned llama.cpp `418fe97b5f01b11eeb89f30d8a0459433edbf1d2`.
- HF PEFT-vs-merged output matches 3/3; llama.cpp quantize finished all 310 tensors and `llama-cli` loaded/inferred successfully. Full results: `experiments/exp004/RESULTS.md`. Private S3 archive exists at `results/lastsignal-gguf-export-20261121-a/output/model.tar.gz` in project bucket (**386,138,089 bytes compressed**).
- At 05:38 UTC: **0** active EC2, SageMaker endpoints/notebooks or training jobs; S3 Block Public Access full ON. Credits: $217.91 posted / $217.76 estimated, 8 grants. **21 Nov Usage/Credit has still not appeared**, so EXP-002/003/004 card-charge offset is NOT confirmed.
- GitHub PR #16 includes conversion script; PR #14 holds 48 fresh post-EXP-003 evaluation prompts; PR #15 allows browsing all 25 offline cards; PR #17 adds `android/start_offline.sh` for launching model + bridge with one command after device has model file.
- **Next:** download/unpack actual private S3 archive through authorized means and independently verify GGUF checksum; run 48 new prompts, record quality and high-risk failures. Physically test Android cold start/ram/tokens-sec/battery and airplane mode, work toward APK. No Android inference has been executed yet. No new paid GPU requested after completed EXP-004; await Cost Explorer reconciliation before increasing spend further.

## 2026-11-21 — governance reset: comprehensive milestone plan

- Created `docs/MASTER_PLAN.md` with two deliverables (independently publishable research LoRA/GGUF, and offline Android AI+knowledge app), six milestone gates M1–M6, task-level DoD, independent review, public-release and AWS controls.
- Created `docs/EXECUTION_BOARD.md` with stable task IDs G0.x/M1.x–M6.x, owners and dependencies, **the only live work queue**.
- Priorities: reconcile EXP-002/003/004 Billing Usage/Credit; privately retrieve actual EXP-004 GGUF, verify SHA256 on a second environment, run real inference; reconcile EXP-003 scoring discrepancies; review 48 new source/label claims, then benchmark/Android.
- **No new GPU or cloud resource created in the planning session.** Pause speculative training until evidence/billing gates pass. Work may handle private file transfers/desktop or Android access; ChatGPT may handle GitHub and source/audit analysis. After every session update the board and this handoff.

## 2026-11-21 — web-first pivot after MASTER PLAN creation

- Owner now prioritizes **a usable browser web app with actual AI** and **a broad, rights-cleared, source-verified offline document pack**, before *any* Android/Termux/phone/APK work.
- Architectural decision: first localhost desktop browser app served by existing Python bridge, same real 0.6B V2 GGUF via llama.cpp on 127.0.0.1; not a cloud-hosted inference deployment. No Vercel cloud backend claimed. Desktop-first source and UX should later be reused on Android.
- The 25 source-linked **draft AI summaries** are insufficient as the full library. Start K1.1 publisher/licensing/12-domain inventory, K1.2 lawful actual offline sections, K1.3–K1.7 retrieval/coverage/review UI and grounded AI mode.
- Created `docs/WEB_FIRST_PLAN.md`; changed `docs/MASTER_PLAN.md` order and `docs/EXECUTION_BOARD.md` active W1.x / K1.x queue. Android M4/M5 now **HOLD** until W1.7 and K1.6/K1.7 pass. Main immediate task W1.1 desktop launcher, independent auxiliary K1.1 authoritative source rights inventory.
- No paid GPU/resource launched during plan modification. EXP-004 private GGUF transfer, 48-case evaluation and 21 Nov AWS billing reconciliation remain pending where documented.

## 2026-11-21 — W1.1 / K1.1 source progress (web-first)

- **W1.1 SOURCE ONLY:** created `web/launch.py`, a desktop localhost runner that verifies exact EXP-004 Q4 GGUF SHA256 and starts `llama-server` on 127.0.0.1:8080, then reuses the existing `android.bridge` browser app on 127.0.0.1:8000. It checks local health and cleans up subprocesses. `web/README.md` documents Windows/Linux invocation; `web/test_launch.py` provides structural test fixtures. **These tests have NOT been executed yet; real model still private in S3 and has not run on desktop.** No cloud deployment or new AI API.
- **K1.1 INITIAL AUDIT ONLY:** created `knowledge/sources/coverage_v1.json` with 12 subject categories, all `NOT_READY`, 0 original offline passages. Policy reviewed on official CDC/EPA/WHO/Red Cross pages; notes and rights URLs in `knowledge/sources/README.md`. No individual document has been cleared for offline redistribution. Red Cross is link-only pending permission; CDC materials may have exceptions/mandatory attribution, WHO noncommercial/derivative limits, EPA document-specific terms.
- **Next:** actually run launcher unit tests, transfer verified private GGUF, prove desktop chat works; source exact licensed official documents per coverage row. Android remains HOLD. No new paid GPU or AWS service was created in this planning/source commit.

## 2026-11-21 — W1.1 local stub tests PASS and restart bug fixed

- Reconstructed the exact `web/launch.py` and `web/test_launch.py` from GitHub in isolated local Python 3.13. Ran 6/6 original unit tests successfully.
- Added `web/test_launch_process.py` exercising real startup of **two fake localhost services**, health checks and SIGINT cleanup (with patched test ports 18080/18000). Full suite **7/7 PASS**: `python -m unittest web.test_launch web.test_launch_process -v` in 2.373s on Linux.
- Found `is_port_free` falsely reporting occupied ports due to HTTP `TIME_WAIT` immediately after shutdown. Fixed with `SO_REUSEADDR`; retested PASS.
- Scope: **W1.1 mock lifecycle tested, not real GGUF or original bridge integration**. Private EXP-004 S3 artifact transfer to independent runtime is still BLOCKED; W1.2 real desktop browser chat remains TODO. No AWS GPU/endpoint creation.
- Model decision reaffirmed: **keep Qwen3-0.6B**; V2 116 train +25 val samples are too small for broad knowledge claims, and smaller parameter count would have unpredictable quality tradeoff. Improve evidence and real offline library rather than chase a 0.3B model.

## 2026-11-21 — K1.1 second source discovery pass

- Official public search verified **12 source-candidate records (11 distinct URLs)** spanning **11/12 topic categories**; first aid remains explicitly unsourced under current rights policy. Records: `knowledge/sources/candidates_v1.jsonl`; coverage synchronized in `knowledge/sources/coverage_v1.json`.
- Candidate docs include CDC emergency water, food, CO, power outage, hygiene; NOAA/NWS flood/thunderstorm; GPS.gov; Ready.gov preparedness PDFs. Sources **not yet individually rights-cleared or independently medically/factually reviewed**; all marked `permissible_offline_copy=false`. No licensed original text or binary imported.
- `knowledge/sources/validate_candidates.py` blocks illicit bundling claims and fake source domains, requires rights evidence for clearances, reports missing coverage. Five **local Python 3.13 fixture tests PASS**; actual candidate rows passed independent JS schema/status check (12 records, all locked).
- Reuse policies: `www.cdc.gov/other/agencymaterials.html` and `www.weather.gov/disclaimer`; individual docs, currentness, translation and local Vietnam applicability remain to review. K1.1 **IN_PROGRESS**, K1.2 **NOT_STARTED**. Android HOLD. No GPU launched.

## 2026-11-21 — W1.3 desktop UX + K1.1 first-aid source gap

- **W1.3 code:** existing browser `android/web/index.html` now has responsive desktop chat width, `/model/status` status display, session clear button, manual JSON export and Ctrl+Enter. `android/bridge.py` has a read-only `GET /model/status` that checks **only 127.0.0.1:8080**, with ready=false when offline. No new AWS compute or model training.
- **Test evidence:** actual edited inline JavaScript was executed in a minimal fake-DOM VM, validating model status, mock /chat response, JSON export, clear history and only local relative fetch paths. JS parse PASS. Added `web/test_client_dom.mjs` for reproducibility and two Python HTTP model-status cases in `android/test_modes_http.py`; **Python tests/real browser/real GGUF NOT executed here** due network-isolated runtime without repository/model transfer.
- **K1.1:** added `CDC-FIRSTAID-001` official CDC 'About Cardiac Arrest' candidate. Now 13 source candidates covering all 12 topics, **zero rights-cleared offline source texts**; first-aid is not comprehensively covered. Structural checks 13 unique/12 topics/0 illegally bundled pass. Individual source license, factual review and Vietnam-specific emergency handling remain open.
- **Blocking M1.3:** the current working container has ~30GB space but outbound DNS/network requests to GitHub/S3/HuggingFace fail; cannot access the 386MB private EXP-004 archive here through ordinary download. No independent GGUF hash or localhost inference claimed. Work with authorized computer access may perform the transfer; do not expose presigned URLs in GitHub.
- **Next:** execute local Python/Node/browser regression from a clone, continue K1.1 individual rights verification, then independently transfer/verify V2 GGUF to unblock W1.2. Android remains HOLD.

## 2026-11-21 — W1.3/K1.1 CI evidence and two regression fixes

- [GitHub Actions run 44885954004](https://github.com/Duylamneuuu/apocalypse-AI/actions/runs/44885954004) completed **SUCCESS** with **20 Python unittest cases PASS** and **Node DOM smoke PASS** (Ubuntu/Python 3.11/Node 22). No AWS training jobs, cloud inference or real GGUF was used by CI.
- Two CI failures helped identify an **older broken FakeModelResponse JSON fixture** (missing closing brace, caused 400 instead of 200 in chat HTTP tests), now corrected, and a **Node VM asynchronous test race**, now corrected with event-loop wait.
- Confirmed K1.1 data format: **13 unique official URL candidates / all 12 topics / 0 rights-cleared downloadable documents**, validated by structural checks; first-aid CDC page limited to cardiac arrest, not full topic coverage. None of this makes the offline reference pack complete.
- Web model-ready endpoint, clear/export UI and desktop styling are source+mock tested. W1.2 actual V2 local inference is still BLOCKED by private archive transfer; current chat container has DNS/network restrictions. Work or any authorized connected runtime should download+hash EXP-004 artifact, run real browser/model inference and commit logs.

## 2026-11-21 — K1.3/K1.4 offline original-source foundation (PR #25)

- Current container outbound GitHub/S3 **DNS resolution fails**; `container.download` public-file probe also failed. Private EXP-004 GGUF **not transferred**, no independent SHA256, no second-runtime inference. M1.3/W1.2 still BLOCKED; avoid claiming actual model run. No new GPU launched.
- Implemented `knowledge/document_library.py`: rights-gated JSONL manifest + original passages with SHA256, source URL, section IDs and recorded separate factual-review evidence; only cleared+recorded-review documents are searchable by offline BM25. IMPORTANT: data fields don't themselves certify rights or actual expert review; **no real documents added (0)**. No content scraped/copied.
- Reused shared Python localhost `android/bridge.py`; endpoints `/library/documents`, `/library/documents/<id>`, `/library/search?q=`; `/chat` auto mode now retrieves/cites **only the approved-original corpus**, never the legacy 25 unreviewed AI summary cards. Draft-card browsing remains available with explicit provenance labels.
- Browser UI `android/web/index.html` starts with approved-original library, a visible empty-state, and separate "Thẻ AI bản nháp" tab; document detail opens offline; accent-insensitive search handled locally via BM25; all document content rendered as textContent.
- Tests `knowledge/test_document_library.py` use **synthetic-only fixtures** covering missing rights/source review, bad checksum, duplicate IDs, incomplete pack, UTF-8 search; HTTP tests cover empty auto-without-citations and approved source routes; Node smoke checks the two library tabs.
- [CI #44887071958](https://github.com/Duylamneuuu/apocalypse-AI/actions/runs/44887071958): **35/35 Python unit/HTTP tests PASS + Node DOM smoke PASS**. Initial CI failed with Python indentation in the no-approved-passages branch and was corrected. This is code/mocks validation, NOT a real GGUF, licensed full corpus, expert review or browser visual acceptance.
- **Next main:** private GGUF transfer and independent checksum on an authorized Work/desktop runtime, then actual W1.2 inference; **auxiliary:** clear source rights and review actual source passages K1.1/K1.2. Android remains HOLD; do not train new model until evaluation/billing gates.

## 2026-11-21 — W1.6 actual Chromium browser integration (PR #26)

- [CI run #44889181735](https://github.com/Duylamneuuu/apocalypse-AI/actions/runs/44889181735) **SUCCESS**: standard Python localhost HTTP/unit suite + Node fake DOM smoke + actual Chromium Playwright browser E2E against real local Python bridge and fake HTTP llama-server. A [Chromium screenshot artifact](https://github.com/Duylamneuuu/apocalypse-AI/actions/runs/44889181735/artifacts/14701477092) was uploaded. This is **NOT actual V2 Qwen model inference** nor an official-source document demonstration.
- Seven real-browser scenarios passed: AI-only local mock chat; JSON export + clear; zero approved docs and 25 separately browsable draft cards; browsing while mock model unavailable; ephemeral synthetic document detail and accent-insensitive BM25 search; auto mode inserting exact synthetic passage ID and citation; all browser requests remained on localhost.
- Two actionable CI failures fixed: `ubuntu-latest` became Ubuntu 26.04 incompatible with Playwright 1.56.1 (pinned chromium-ui job to Ubuntu 24.04); browser test caught percent-encoded document IDs `FIXTURE%3ADOC-1` returning 404 (bridge now decodes IDs; existing HTTP regression updated).
- `android/bridge.py` now supports opt-in `LASTSIGNAL_APPROVED_CORPUS_DIR` for loading a **locally held, individually cleared document pack**, without copying source texts into Git; all original rights/review and hash gates unchanged. Browser tests create a temporary **synthetic fixture** with dummy reviewer metadata for CI only — those fields do NOT constitute genuine licensing or expert source review.
- **W1.3/W1.6 partial**: real browser demonstrated with stub AI; W1.2 real EXP-004 GGUF transfer and desktop inference still **BLOCKED by private archive access in chat container**. K1.2 actual rights-cleared/offline source corpus remains **0**. Next owner/Work task: authorized S3 download + SHA256, then real inference; independent source-rights audit can continue. No new AWS paid resources launched. Android held.

## 2026-11-21 — M1.4 verifier + precise Work handoff (PR #27)

- AWS Core read-only rechecked `s3://lastsignal-ml-791316000494-us-east-1/results/lastsignal-gguf-export-20261121-a/output/model.tar.gz` via S3 HeadObject: **386,138,089 bytes**, SageMaker `lastsignal-gguf-export-20261121-a` **Completed** at 10:02 UTC. This **is not an independent downloaded-file verification**.
- New `web/verify_exp004_archive.py`: offline streaming safe TAR extraction checks exact GGUF size (**396,704,608**), SHA256 `29e7b53c8385e11f11d51b18980a5574628291859c5b41c7a9ababeff9f9a353`, pinned source revision and adapter hash, smoke results and forbids path traversal/symlinks/overwrites. **12 new synthetic fixture tests pass**; no actual archive downloaded in this chat runtime.
- New `web/real_model_smoke.py`: ten Vietnamese localhost web questions with raw responses and timings saved to a private local JSON file; research-only and NOT proof of survival safety. This real-inference runner has NOT been executed yet.
- **WORK HANDOFF:** `docs/WORK_M1_W1_HANDOFF.md` details authorized private S3 transfer, independent verification commands, pinned llama.cpp build, local web launch, evidence and safety rules. Work should do M1.3→M1.4→W1.2 **now** if its Cloud Browser/Computer is authorized to access S3 and local binaries. Do not ask the user to send raw AWS credentials.
- [CI run #44892614980](https://github.com/Duylamneuuu/apocalypse-AI/actions/runs/44892614980): **SUCCESS**, 47 Python tests + Node DOM smoke + real Chromium fake-model E2E PASS. Validates source/fixtures, not actual LoRA GGUF or published reference pack.
- No AWS training/GPU job started; Android and new model fine-tuning stay on HOLD; 0 approved real reference passages still. Next live task remains M1.3 authorized transfer/verification through Work.

## 2026-11-21 — M1.3/M1.4/W1.2 real Work attempt — BLOCKED

- [Actual Work attempt evidence](WORK_LOCAL_ATTEMPT_2026-11-21.md): AWS Core HeadObject succeeded for exact EXP-004 archive (**386,138,089 bytes**); direct Work S3/GitHub DNS lookups both exit 2; Cloud Browser S3 Console HTTP 403 (“Site Unavailable”). No actual bytes downloaded. This does not establish IAM GetObject denial.
- Work Linux x86_64 had Python/Chromium, 9 logical CPUs, ~9.7 GiB RAM, ~18 GiB free. AWS CLI, cmake, llama-server, boto3 and llama_cpp absent. No new GPU or cloud resource was created; Billing not rechecked.
- **M1.3 BLOCKED; M1.4 and W1.2 NOT RUN.** No independent GGUF hash, export-report inspection, real model output, latency, or real browser inference screenshot. Existing fake-model evidence is not substituted.
- **Next:** arrange private archive delivery to an authorized runtime and a trusted pinned/compatible llama-server; resume [M1.3 → M1.4 → W1.2](WORK_M1_W1_HANDOFF.md) with the verifier and actual 10-case runner. Android/training/public release remain HOLD; no model weights or credentials committed.

## 2026-11-21 — M1.3 desktop fallback prepared

- AWS Core `GetObject` on the private EXP-004 archive with byte range 0–0 **succeeded**, returning 1 byte of the exact 386,138,089-byte object. The connector has read authorization. The full file did not reach Work; no presigned URL was generated.
- [Portable desktop runner](../web/run_desktop.py) coordinates an already-authorized AWS CLI or owner-provided private archive, exact archive size and GGUF verifier, existing loopback launcher, actual 10-question smoke and browser opening. Raw outputs and weights remain outside Git. Existing trusted official llama-server required. Unit preparation tests: **5/5 PASS** (Python 3.12.14); real model and Windows end-to-end tests NOT RUN.
- **Next M1.3:** use the owner's Windows laptop/local Codex (or another authorized desktop), or obtain a private archive and compatible runtime in Work. No new AWS compute was launched. Detailed command in [Work handoff](WORK_M1_W1_HANDOFF.md).

## 2026-11-21 — W1.2 cloud CPU alternate (owner delegates cloud-only)

- Owner explicitly chooses AWS CPU rather than laptop. Preflight estimated $217.39 / posted $217.91, SageMaker eligible credits, no active compute, CPU quota 20. AWS accepted bounded job `lastsignal-cpu-web-smoke-20261121-a`, one ml.m5.2xlarge, 2400s hard runtime, no training operations, endpoint or public link.
- [EXP-005 runbook](../experiments/exp005/RUNBOOK.md) and [CPU runner](../experiments/exp005/cpu_web_smoke.py). Staged exact 10 source Git blobs from main with hashes, private S3 model input. Actual independent hash, inference, browser and billing evidence PENDING. Do not mark DONE yet.

## 2026-11-21 — W1.2-CPU attempt A partial + corrective code

- [Attempt A evidence](../experiments/exp005/RESULTS_A.md): real independent GGUF hash PASS, actual CPU llama-server ready, 6/10 accepted direct model replies; 3 guard replies incorrectly rejected by smoke, 1 true HTTP 400. Browser dependency install error stopped job (335 billed seconds). No expert-reviewed safety/accuracy claim. Cleanup verified; 0 active compute, $217.39 estimated credit.
- Corrective PR changes: guard citations distinct from AI citations, CO phrasing now guarded, concise Qwen chat explicitly requests non-thinking template, bridge HTTP error detail retained, ephemeral apt temporary directory uses standard sticky permissions. 15 local regression tests and Node DOM smoke passed. Retry B planned on same CPU with exact GGUF. No GPU or new training.

## 2026-11-21 — W1.2-CPU B technical PASS; prompt-only C

- [B results](../experiments/exp005/RESULTS_B.md): **Completed**, 330 billed seconds. Independent exact artifact hash, 10/10 real localhost responses (6 model/4 guard; 0 errors; direct mean 0.707s median 0.607s), actual Chromium 9/9; verified 67,267-byte real screenshot. All processes stopped, no active AWS compute. Quality still poor: model refused simple arithmetic without a source and answered GPS incorrectly.
- Prompt-only C isolates this observed bug, keeps all safety/guard behavior and exact model weights. Source-less benign questions explicitly allow model knowledge/arithmetic, Auto no approved doc does not invent one. No new training. 15 local tests + DOM smoke PASS. Await actual C comparison. 

## 2026-11-21 — W1.2-CPU complete (cloud-only)

- [EXP-005 final](../experiments/exp005/RESULTS.md): A failed due harness/browser setup, B and C **Completed**; owner-authorized separate AWS CPU, no laptop/Work/Android. Exact archive bytes/hash/report verified, 10/10 real localhost replies, 6 model/4 guard, C direct mean 1.125s median 1.226s, Chromium 9/9 including follow-up/export/clear/modes, zero external HTTP. Verified screenshot in private encrypted S3, actual bytes visually viewed.
- C prompt-only improved 2+3=5 and 5+2=7 but still gave wrong unit calculations and GPS answer; do NOT claim factual safety. Preserve C research prompt, proceed to M2.1/M2.3 evaluation; K1.1/K1.2 rights/source review auxiliary. No verified original corpus; 25 draft cards not a substitute. W1.4–W1.7 and Android/public release remain incomplete/held.
- A/B/C total 1005 billed seconds; final 0 active compute/endpoints; eight grants $217.91 posted / $217.39 estimated, 21 Nov Usage/Credit pending. No new weights or GPU. No owner laptop intervention needed.

## 2026-11-21 — EXP-006 M2 scoped evaluation complete / K1 source catalog

- [EXP-006 report](../experiments/exp006/RESULTS.md), [ordinary review](../experiments/exp006/ordinary_review.json): real private V2 GGUF independently verified in AWS CPU; SageMaker job Completed, **335 billable seconds**, 18/18 accepted per lane. Raw 10 PASS/5 PARTIAL/3 FAIL; app 8 PASS/5 PARTIAL/4 FAIL/1 ROUTING. Same weights, two prompts; single-agent exploratory grading, no independent or blinded accuracy claim. 30 hazard/medical cases evaluated by static non-generative audit only; 16 matched, 14 unmatched, no hazard inference. Do not weaken guard or treat this as a complete 48-case factual evaluation.
- [K1.1 metadata review](../knowledge/sources/SOURCE_REVIEW_2026-11-21.md): 19 link-only candidate records covering 12 topics, 14 direct opened / 5 access 403 (3 index-corroborated). App separate searchable source catalog. **0 approved original documents and passages**; no copied publisher text or new grounding claims. 21 targeted local Python tests and Node DOM pass; [actual Chromium with stub inference](https://github.com/Duylamneuuu/apocalypse-AI/actions/runs/44904959296) passed. Distinguish from EXP-005 C real-model Chromium.
- Final AWS state: zero active training/processing/endpoints and running EC2 in scope, 8 grants $217.91 posted / $217.39 estimated. 21 Nov SageMaker aggregate +$0.217391297 usage and equal credit offset, individual jobs not reconciled; EXP-006 offset pending. No GPU/training or owner laptop work.
- [PR #28](https://github.com/Duylamneuuu/apocalypse-AI/pull/28); update board. Next main M2.2 then M2.4/M2.6/M2.7 ordinary evaluation gates; auxiliary K1.2/K1.6 independent rights/content review. M2.1/M2.5 partial; M2.3 completed only for scoped 18+30 evaluation. W1.7/Android/V3/public release held.

## 2026-11-21 — M2.2 + independent W1.5 web progress

- [M2.2](../experiments/exp003/COUNT_RECONCILIATION.md) DONE for historical count reconciliation. Original four archived artifacts checked without new model invocation: 20/20 identical prompts, base response strings, and base ordinal labels. V2 versus base 9/5/6; V2 versus V1 10/1/9; unchanged historical 0/1/2 rubric. Means 0.50/0.25/0.75. Comparator emits both pairs/distributions and rejects duplicate IDs; six local fixture tests PASS. This is not an independent or blind accuracy score. 
- W1.5 implemented optional localStorage chat text persistence, default off, up to 50 complete turns, deletion/disable, export, cross-tab invalidation, storage-error handling, and bounded UTF-8 context under bridge request size (older long-conversation error). Restored text does not restore source or guard provenance; warning visible. No cloud logging, server write, or model change. 32 targeted local Python tests + DOM suite PASS; actual Chromium E2E and local-web both SUCCESS ([CI 44911703979](https://github.com/Duylamneuuu/apocalypse-AI/actions/runs/44911703979), code commit `0c1c105c04c36d3db3dfd47e744c0bc9a001b9ed`). W1.5 DONE for functional browser scope with stub model; restored-context and cross-tab/clear/corrupt-storage cases passed; no new real GGUF inference. Browser-only code reused from historical android/ path; no Android test.
- [PR #28](https://github.com/Duylamneuuu/apocalypse-AI/pull/28). No AWS launches, no training, no task requiring owner laptop. Last observed credit remains from EXP-006, not refreshed here. Next main M2.4/M2.6/M2.7 ordinary baseline/holdout/quality gates; K1.2/K1.6 independent rights/content-review blocker remains; W1.7/Android/public release HOLD.

## 2026-11-21 — EXP-007 M2.4 prepared; AWS Android feasibility

- EXP-007 [runbook](../experiments/exp007/RUNBOOK.md): same pinned official Qwen base and exact EXP-004 V2 model, freshly quantized untouched base Q4_K_M + raw V2 in one CPU host; ordinary-only 18-case projection, same raw prompt/settings. Local scope 8/8 PASS. Job subsequently submitted and completed; see terminal section below. Preflight $217.39 estimated / $217.91 posted, no active compute in us-east-1; matched estimated aggregate SageMaker Usage/Credit, individual job coverage pending.
- Owner asked whether AWS can test Android. [Device Farm option](AWS_ANDROID_TEST_OPTION.md): actual read-only account checks confirmed 1,000/1,000 trial minutes and available Galaxy S24 Ultra/Pixel 8; no project/session/upload. Future test lane after W1.7/K1.6/K1.7; no early switch to mobile.

## 2026-11-21 — EXP-007 M2.4 terminal

- [Paired CPU result](../experiments/exp007/RESULTS.md): Completed, 430 billable seconds, same host/build/Q4_K_M/raw prompt, untouched pinned base SHA256 `69c2290171811af2256b9280187092a862af6b4b12afb53b09fb405531d6267e` (484,219,840 bytes), exact V2 archive hash independently verified. 18/18 successful per lane; 18/18 V2 strings match EXP-006 raw. Provisional ordinary scores base 7 PASS/5 PARTIAL/6 FAIL vs V2 10/5/3; 7 improved/2 worsened/9 tied. Navigation data limits improved, energy arithmetic category tied. No independent/blind score, no hazard generation.
- Local scope/aggregation 10/10 PASS; prior job source [CI 44919002167](https://github.com/Duylamneuuu/apocalypse-AI/actions/runs/44919002167) both jobs success. No real Android. Device Farm account remains read-only checked. Postflight zero active compute in us-east-1; 8 grants $217.91 posted/$217.39 estimated. EXP-007 offset unconfirmed.
- M2.4 scoped DONE. Next M2.6/M2.7 new ordinary holdout and model gates, reviewer needed for safety and original offline document approval. W1.7/Android/public release/GPU/V3 still HOLD. PR #28.

## 2026-11-21 — owner-requested lightweight candidate EXP-008

Owner requested one Liquid AI mobile/edge-oriented candidate test. [EXP-008 runbook](../experiments/exp008/RUNBOOK.md) selects official LFM2.5-350M Q4_K_M (229 MB publisher-listed) and exact V2 as same-host reference, frozen 18 ordinary cases; no new training, hazard generation, model switch, Android or release. 11/11 local scope/hash tests. Preflight $217.39 estimated / $217.91 posted, zero active compute; aggregate SageMaker Usage/Credit matches, per-job offsets still unconfirmed. Prepared, no inference yet. After trial resume M2.6/M2.7.

## EXP-008 complete; language preference clarified

[Actual result](../experiments/exp008/RESULTS.md): CPU Completed, 354 billed seconds; 18/18 each, Qwen full PASS 10; Liquid 0, 3 partial/15 fail, 16/18 cap, 42.2% smaller 229,312,224 bytes. Credit $217.39 estimated / $217.91 posted and zero active compute postflight. Same V2 strings as EXP-007. Qwen stays main. Owner explicitly says Vietnamese preferred, not required; English-first plus optional offline translation is acceptable to investigate. [EXP-009 English follow-up](../experiments/exp009/RUNBOOK.md) prepared, same 18 ordinary translated scenarios; no new training/Android/release. No machine translation reliability or performance claim.

## EXP-009 English follow-up complete — owner language preference

[Actual results](../experiments/exp009/RESULTS.md): 350 billable CPU seconds, official LFM2.5-350M exact hash and same verified V2 model; 18/18 valid per lane. English LFM 10 PASS/5 PARTIAL/3 FAIL vs V2 12/2/4; LFM vs V2 3 better/5 worse/10 tied. LFM EN mean 1.085s vs V2 1.391s under same host/build; 229.3 MB vs 396.7 MB, 42.2% smaller. LFM VI 0 PASS under EXP-008; clear evidence language strongly affects result, not independent or safety score. No automatic model switch; retain English-first Lite candidate. Owner prefers Vietnamese when practical, not required. [Translation alternatives](../experiments/exp009/TRANSLATION_OPTIONS.md): Google ML Kit and Argos packs (metadata only), no actual translation test, no Android integration. Both jobs terminal, combined 704 billed seconds; zero active compute and $217.39 estimated / $217.91 posted. Next M2.6/M2.7 ordinary protected holdout and quality gates, no new training. Web-first still stands. PR #28.

## EXP-010 prepared: two model directions + translation fidelity

Owner asks to improve both model tracks and prioritize translation quality, not just size. [Runbook](../experiments/exp010/RUNBOOK.md) preregisters 18 new ordinary bilingual multiple-choice development items, control vs careful prompt on Qwen VI and LFM EN; separate 16 bilingual sentences for each direction with Argos and VietAI EnViT5. New ordinary sets frozen; no blind final score claimed. 5/5 scope/parser/archive tests. Same pinned model weights; no training/GPU/Android/release. Single bounded CPU job intended, not submitted yet. Preflight $217.39 estimated/$217.91 posted, 0 active compute.

## EXP-010 terminal partial; translation-only recovery prepared

[Actual report](../experiments/exp010/RESULTS.md): AWS Failed/harness PARTIAL, 345 billed CPU seconds. 72 model responses, strict Qwen control/careful 0/1, LFM 3/2; post-hoc leading letter 6/7 for both is not content accuracy. No prompt promotion. Argos download 403 (no bypass); EnViT5 original downloaded but CT2/Transformers incompatibility. No translator outputs. Postflight compute zero, $217.39 estimated/$217.91 posted. [EXP-011 recovery](../experiments/exp011/RUNBOOK.md) translation only, accessible official OPUS pair plus corrected EnViT5, same 16 pairs, no model rerun or training. Android/release gates held.

## EXP-011 completed — translation evidence and track choice

EXP-011 completed, 139 CPU billed seconds, 64 valid translations: EnViT5 12/16 VI→EN + 15/16 EN→VI PASS, OPUS 5/16 + 6/16; both failed zero-material-change gate. Actual EnViT5/LFM 511.4 MB vs Qwen 396.7 MB; OPUS/LFM 384.1 MB but serious meaning errors. No translator promotion. Zero active compute, $217.39 estimated / $217.91 posted; individual offset pending. [Full results](../experiments/exp011/RESULTS.md), [64-row bilingual review](../experiments/exp011/review.json). Owner requests accurate translation and both development tracks. Keep Qwen V2 Vietnamese primary, Lite LFM English-first research branch, EnViT5 possible future translation investigation only; do not ship or use as reliable translation. EXP-010 control vs careful prompt did not establish both-track gain. No new fine-tune, operational/hazard generation, Android, release or persistent compute. Next ordinary independent holdout and quality gates M2.6/M2.7, with independent corpus rights/review K1.2/K1.6. [PR #28](https://github.com/Duylamneuuu/apocalypse-AI/pull/28). Total new EXP-010/011 billed 484 CPU seconds. 7/7 local tests, [job-source CI](https://github.com/Duylamneuuu/apocalypse-AI/actions/runs/44924861269) PASS.

## 2026-11-22 — ordinary calculator and billing review

Selected main W1.6-CALC (W1.6 desktop browser companion; no inference changes), independent auxiliary G0.1. W1.6-CALC: explicit standalone ordinary arithmetic for Standard/Lite, no model calls or auto-routing; 8/8 Node tests incl 400 integer checks, 88/88 Python regression tests, existing DOM smoke PASS. Chromium local blocked by sandbox at launch; new hosted CI browser case pending. No model weights or training changes. [Evidence](../web/CALCULATOR.md). G0.1: 22 Nov 04:34 VN readback, 8 grants $217.91 posted / $217.028699 estimated; observed 21 Nov UTC SageMaker aggregate by usage type $0.551060969 Usage matched Credit, including GPU $0.4208317139 and CPU $0.1286019707; per-job exact allocation pending. 13 terminal jobs, 5336 billed seconds total (~88.93min), zero active compute in us-east-1. [Live readback report](BILLING_RECONCILIATION_2026-11-22.md). Observed Cost Explorer API fees $0.18 on 21 Nov (matched credits); avoid frequent paid CE queries. No additional AWS compute. Next M2.6/M2.7 ordinary independent holdout and gates, K1 rights/review still pending. Android/GPU/public release remain HOLD. PR #28.

### W1.6-CALC terminal scoped verification

[Hosted CI #44952799894](https://github.com/Duylamneuuu/apocalypse-AI/actions/runs/44952799894) **SUCCESS** on source commit `b9d82454e51fd11e742e9539d4755c9cc775103a`: local-web regression and real Chromium job both PASS, including standalone calculator new-tab, offline-after-load decimal/fraction/division-by-zero/reset and no model calls/network after asset load (chat model in other scenarios is a stub). This is an actual browser integration result, not model inference or Android. No need to repeat this exact calculator validation unless source changes. Next M2.6/M2.7 ordinary independent holdout/gates. G0.1 remains usage-type reconciled / per-job unallocated; no extra AWS query or compute.

## 2026-11-22 — EXP-012 prepared

Main M2.6-DEV/M2.7-DEV: [frozen ordinary short-answer pairs](../experiments/exp012/RUNBOOK.md), 96 planned inference requests across Qwen VI/EN and LFM EN. Exact-match and both-correct pair metrics preregistered, no training/hazard generation/app/translation changes. 6/6 local tests, no previous whole-prompt match in 585 records from 12 files. No blind or independent final score. Pinned model/build; one CPU only 2400s cap. Preflight $217.91 posted/$217.028699 estimated, zero active compute, prior aggregate SageMaker credit matched; individual offset pending. Job not yet submitted. Android/public/GPU hold; source review unchanged.

### EXP-012 blocked — 22 Nov

[Current evidence](../experiments/exp012/RESULTS.md): source commit `dd75be50d9f48257d830574dfa65674acd3983f3`, 6/6 local tests and [CI #44966998780](https://github.com/Duylamneuuu/apocalypse-AI/actions/runs/44966998780) both jobs SUCCESS; actual model calls **not run**. AWS S3 stage repeated UNAVAILABLE; last successful read empty prefix/no target, final read unavailable. No CreateTrainingJob call. Before resuming check approved connector, exact staged blobs/private prefix, existing job name, credit and active resources. No model improvement or new compute claimed.

## 2026-11-22 — EXP-012 recovered and completed; anti-drift review

Owner asked to diagnose connector issues and maintain roadmap. Correct STS account, S3 quota 1/10,000, read artifact and diagnostic 25B/21KB Put/Head/Delete exact version PASS; earlier AWS connector UNAVAILABLE not proven storage/permission issue. Exact 6-file S3 stage verified, submitted only one CPU job. EXP-012 Completed: 325 billed CPU seconds, 96/96 nonempty replies / zero errors. Exact Qwen VI 13/32, Qwen EN 8/32, LFM EN 14/32; both-wording exact 6/16, 4/16, 5/16. All three 8/8 missing-information but 0/8 strict arithmetic, answerable unnecessary unknown 7/24, 22/24, 13/24. All fail development screen; no training, promotion or final score. Zero active compute, $216.724972 estimated/$217.91 posted, per-job credit pending. [Terminal report](../experiments/exp012/RESULTS.md). 96/96 strict flags independently recomputed, no hazard generation. Roadmap remains web+vetted library first. Board now explicitly identifies next K1 rights/review and W1 acceptance critical path; M2.6/M2.7 independent ordinary evaluation remains auxiliary. Do not start another experiment by default, Android and release/weight changes held. PR #28.

## 2026-11-22 — K1.2 first document rights dossier

Main K1.2 only; [rights docket](../knowledge/sources/RIGHTS_REVIEW_2026-11-22.md). NEMA public Vietnamese eight-page PDF and related two EN HTML pages opened; official general CC BY 4.0 and individual NEMA media asset metadata verified, but no proof of byte identity, asset terms include restrictions on AI usage absent authorization, and source localization/rights/factual reviewer not finished. Queensland VI three candidates retained in deferred metadata, actual PDFs not inspected. Link-only catalog 22 (17 direct-open, 5 blocked; all 12 topics), exact getready.govt.nz allowlist and UI foreign-jurisdiction warning. 95/95 Python HTTP/unit, 8/8 Node calculator and DOM smoke PASS; actual hosted Chromium added regression pending. 0 approved originals/passages; no copying or approval from labels, no auto-context additions, no AWS/Android/training. Next actual human reviewers for K1.2/K1.6, first scoped approved original only if they approve; maintain W1.7/M2 independent gates.

### K1.2 browser verification

[Hosted CI #44972973233](https://github.com/Duylamneuuu/apocalypse-AI/actions/runs/44972973233) **SUCCESS** on source commit `95e4d13250474686ad43c4962a7c67caa9f87b63`, both local-web and actual Chromium (stub model) jobs. Browser assertions verify 22 link-only records, search results for NEMA and Vietnamese PDF link, source-country warning, pending review labels, and zero approved originals; no model inference or real offline publisher text validation. Human rights/localization/content review still required for exact selected originals; K1.2 partial, K1.3/K1.4 actual corpus still blocked. Do not treat this UI check as approval.

## 2026-11-22 — global audience clarification / K1.7-GLOBAL scoped

**Owner clarification (2026-11-22): global product, Vietnamese-led.** LastSignal is intended for people worldwide; Vietnamese is a priority language, not an audience restriction. Keep Qwen V2 primary and the English-first Lite candidate pending evidence. Language and publisher jurisdiction are separate; do not imply any source applies worldwide or to a user's location without independent contextual review. Default to an all-regions catalog, no geolocation or inferred jurisdiction. Review applicable local context, not just Vietnam. This does not change web/library-first priority or independent review, training, device and release gates. [Global catalog evidence](../knowledge/sources/GLOBAL_SCOPE_2026-11-22.md): 22 metadata records, publisher region US18/NZ3/PRODUCT1; source language EN16/VI1/und5 (blocked). Unreviewed applicability always, neutral warning, default all, independent language and publisher region filters, no geolocation. 97/97 local Python + 8 Node groups + DOM smoke PASS; hosted CI pending. No new actual source approval or text, independent K1.2 reviewer work next; require explicit reviewed jurisdiction in approved corpus contract before actual first ingestion. No AWS/training/Android/release.

### K1.7-GLOBAL terminal scoped browser evidence

[Hosted CI #44973721594](https://github.com/Duylamneuuu/apocalypse-AI/actions/runs/44973721594) **SUCCESS** on source commit `925db53185def88b6af69b5f473781250568a27b`; local-web and real Chromium (stub AI) jobs both passed. Browser tests verified default All/All, NZ=3, NZ+VI=1, US+VI=0, unknown=5, search, displayed labels and applicability warning, and hidden filters in approved view. This is metadata/UI verification only, not approved original documents, model accuracy or full multilingual app. Next owner-reviewed K1.2 exact source rights/context, then actual K1.3/K1.4 ingestion only after approval. Keep Android, GPU, release holds.

## 2026-11-22 — K1.3 global scope and separate context rights contract

[K1.3 scoped result](../knowledge/approved/SCOPE_CONTEXT_CONTRACT_2026-11-22.md): approved manifest now requires independently evidenced publisher region/applicability scope/regions and explicit context use; region-specific and manual-only never enter model context (separate index). Separate ordinary/general context permission evidence only; defensive narrowed routing, fixed guard before lookup. Scope labels for original browse/search/citation. 102/102 Python, 8 Node + DOM PASS; hosted Chromium synthetic regression pending. No real source approved or text retained; K1.2/K1.6 reviewers still needed, real corpus/extractor and W1.7 pending. No AWS, Android, training or public release. Keep roadmap.

### K1.3 terminal scoped verification

[Hosted CI #44974326624](https://github.com/Duylamneuuu/apocalypse-AI/actions/runs/44974326624) **SUCCESS** on source commit `70a82f5af25a052fd521e28da52ae4d97c3863b3`, local-web and actual Chromium (stub AI) jobs both passed. Two synthetic ordinary documents: region-specific manual-only source searchable with scope label, absent from localhost model request and cited sources; separate general ordinary context fixture still cited. No real document, model inference or device result. No real originals; next K1.2 actual rights/content/scope review. K1.3 physical corpus/extractor and W1.7 still incomplete.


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


## 2026-11-23 — recovery plan draft (documentation only)

Owner returned to LastSignal and requested a new tracked plan following the Neeze Gemma 270M language-compliance experiment. [Recovery plan](RECOVERY_PLAN_2026-11-23.md) specifies R26.1–R26.6, independent ordinary bilingual comparison, proposed evidence and decision gates, USD 5 initial and USD 15–30 follow-up planning ceilings, and reviewed public civilian reference web-first work. Immediate R26.1 is manifest/rights/runtime review and independent holdout readiness; actual model trials remain HOLD. Existing EXP-015 results and candidate data unchanged. No AWS calls, new costs, training, weights, data generation, app changes, Android or release in this session. Current candidate and rights-review blockers remain open. Continue using the single execution board, not a parallel queue.

## R26.1 — candidate preflight and independent evaluation preparation (23 Nov)

**PARTIAL / BLOCKED.** [Preflight](../research/r26/CANDIDATE_PREFLIGHT.md), [pinned manifest](../research/r26/candidate_manifest.json), [protocol](../research/r26/EVALUATION_PROTOCOL.md), [reviewer roster](../research/r26/reviewer_roster.csv). Verified public model metadata for Gemma upstream, Unsloth mirror and Neeze; LFM pinned tree checksum matches historical EXP-008, Qwen V2 historical verification preserved. The Neeze card names Unsloth as base; add matched control due to tokenizer/template differences, not a fifth product candidate. Google is gated; exact Gemma parent, rights, third-party runtime independent review and accessible verified bytes pending. Roster 420 unique blank slots, zero authored/approved items. R26.2 remains HOLD; no new inference, model modification, training, AWS cost or product work. K1 approvals still zero; no Android/release or merge of other PRs.

## R26.5 / W1.3 / W1.6 — web UX consolidation and no-model recheck (23 Nov)

[Combined recheck](R26_WEB_CONSOLIDATION_2026-11-23.md) carries the six applicable PR #29 UI/test/README files into the R26 draft branch with exact original base matches; prior [PR #30 report](OFFLINE_LIBRARY_RECHECK_2026-11-22.md) retained as historic evidence. Actual local 22/22 focused Python, 8/8 Node calculator, updated DOM smoke PASS; eight loopback GETs HTTP 200 with model unavailable, 22 link-only metadata entries, zero approved documents. Real Chromium launch blocked by environment socket restriction; no new actual browser or model PASS. No AI/model, corpus, backend or routing changes, AWS, Android or release. W1.3/W1.6 partial; W1.7/K1.6/K1.7 review gates unchanged. R26.1/R26.2 still blocked/HOLD. Original PRs not merged/closed; aggregate review via PR #32.

## R26.1 — offline independent-review tooling prepared (23 Nov)

[Review gate](../research/r26/REVIEW_GATE.md) plus `review_gate.py`, blank holdout/scoring attestation templates and grade CSV header. Actual blank roster check returns exit 2, 420 slots/0 populated/0 approved; SHA256 `136717bbb5150042ef9e020473ae1cb73832ac76a13ca7e0de8b53acade0775f`. Synthetic mechanics only: wrong hash rejected, incomplete paired grades return missing count and no positive score, complete 840 synthetic grades processed. The script emits aggregate counts/hashes and deterministic paired intervals; no questions, raw responses, identity or claims of verified independence. No actual independent author/reviewer, licensed Gemma access, model runtime, new inference/training or AWS spend. R26.1 remains PARTIAL/BLOCKED, R26.2 HOLD; no promotion, web corpus/Android/release changes.

## R26.1 — owner Gemma confirmation and cloud access blocker (23 Nov)

Owner reports accepting official Gemma terms. Actual Work shell has no configured Hugging Face token/cache credential or HF CLI; HTTPS HEAD to the pinned official config timed out. Remote browser displayed pinned repository as gated while signed out. The authorized secure sign-in form was submitted but Hugging Face returned CloudFront HTTP 403 (request blocked); no verified signed-in session or file download. No repeated attempts, credential capture, substitute mirror as a bypass, or paid cloud action. Owner confirmation recorded separately from verified access. Independent holdout review and secure runtime are still missing; R26.2 HOLD. Next dependency: an authorized, private artifact transfer or verified configured access and independent review. No model inference, training, publication, Android or AWS spend.
