# LastSignal — proposed recovery plan (2026-11-23)

**Status:** DRAFT for owner review. No experiment has been run for this plan. The existing [master plan](MASTER_PLAN.md), [execution board](EXECUTION_BOARD.md), and [operations policy](OPERATIONS.md) remain authoritative until reviewed. All budgets below are planning ceilings, not permission to bypass billing or review gates.

## Objective

LastSignal remains a Vietnamese-led, globally usable offline project with two independently measurable outcomes:

1. A practical local web app for ordinary conversation, exact everyday calculations, and direct browsing of independently reviewed, legally reusable civilian public-disaster preparedness references. The user can retrieve exact source material without model inference. No claim of rescue-grade reliability.
2. An isolated research study of bilingual tiny language models on non-safety-critical educational and everyday language tasks. The study may eventually yield a compact independent research artifact, subject to licensing, evaluation, and explicit release review. The standalone model study is not an emergency guidance model or a product integration decision.

The immediate question is whether the new 270M candidate exhibits a meaningful, reproducible language-behavior advantage and whether a tiny model is still worth further research. A mobile-friendly size is desirable; Vietnamese is prioritized while English remains useful. Continue to finish web/library before device work.

## Evidence and constraints

- [EXP-005](../experiments/exp005/RESULTS.md) verified the private Qwen V2 396,704,608-byte GGUF on an independent AWS CPU runtime and actual browser workflow. This was a technical pass, not a reliability pass.
- [EXP-015](../experiments/exp015/RESULTS.md) recorded 108/108 real replies. Strict results: Qwen V2 VI 8/36, EN 8/36, LFM EN 10/36; answerable-only 3/30, 2/30, 5/30. These are developer-visible diagnostics, not blinded generalization estimates. No further tiny repeated probes on them.
- [Ordinary educational candidate batches](../data/ordinary-sft-prep-v3/README.md) contain 600 candidate rows across 300 paired concepts; no independent approvals, sealed holdout or tokenizer preflight. Do not treat them as a product training set.
- [Source rights docket](../knowledge/sources/RIGHTS_REVIEW_2026-11-22.md) currently has zero approved offline originals. Link-only records do not count as approved content.
- External [Neeze blog](https://neeze.github.io/docs/practical-ai/weight-programming-lfm3-to-gemma/) and [model card](https://huggingface.co/Neeze/gemma-3-270m-it-vi-steer) report about 52% language compliance with a front instruction, 63% with the best baseline prompt and 70% with the modification on 300 English questions requesting Vietnamese. This is a ~7 percentage-point gain over the stronger prompt baseline, not a knowledge or overall reasoning gain. The card acknowledges possible capability regressions and requires custom runtime code. No GGUF portability, reproducibility or publication rights assumed.
- [MIT CSAIL Weight-Space Programming report](https://rikiyat.github.io/blog/weight-space-programming/) is early research on interpreting and editing weights, not validation of this project. It motivates assessing the published language-only candidate. It does not establish a general improvement method.

## Proposed execution queue

One active principal task plus one independent auxiliary task. Do not begin a subsequent stage just because a cost ceiling remains.

| ID | Stage | Initial status | Main evidence / exit condition |
| --- | --- | --- | --- |
| R26.1 | Confirm candidate identity and independent evaluation readiness | TODO | Frozen study scope, manifests, rights/runtime review, independently reviewed held-out items and grading rubric |
| R26.2 | Compare the four existing checkpoints on ordinary language tasks | HOLD until R26.1 and budget preflight | Real paired outputs, masked scores, timing/size/RAM and cost/cleanup evidence |
| R26.3 | Decide whether language research is worth continuing | HOLD until R26.2 | Signed-off comparison and stop/continue decision |
| R26.4 | Conditional ordinary educational research follow-up | HOLD until R26.3, independent review and existing M2/M3 gates | Separate hypothesis/protocol, rights/quality approval and fresh evaluation; no product integration implied |
| R26.5 | Web/library recovery (links to K1/W1) | TODO; independent auxiliary | Approved civilian public reference content, functioning offline browsing and exact source attribution; existing W1/K1 exit gates |
| R26.6 | Device and release decision | HOLD until W1.7 and K1.6/K1.7 | Real device evidence if access exists, separate rights/release review |

### Stage 1 — R26.1 → R26.2 → R26.3 (cumulative estimated ceiling USD 5)

**Candidates (no new weights):** Gemma 3 270M IT original, Neeze's published Gemma 270M Vietnamese-language candidate, existing LFM2.5 350M candidate, and existing Qwen3 0.6B V2. Verify exact revisions, licenses, hashes, model format and actual model byte counts. Include the untouched Gemma as the paired control; use the same approved settings and task wording for a fair comparison. Record tokenizer/runtime differences rather than treating them as identical. Qwen V2 remains the historical baseline; no candidate is promoted on the basis of this study.

**First, an evidence preflight, preferably with no paid compute:**

- Record the source/revision, licensing and architecture of each checkpoint, its official runtime support, whether custom code is required, and whether the comparison is executable in an authorized environment.
- Treat external executable code as untrusted until independently reviewed and pinned. Do not enable remote custom code in the credentialed AWS environment; a candidate that cannot be safely loaded remains BLOCKED. Do not substitute a different checkpoint or claim a GGUF equivalent.
- Preregister an ordinary bilingual language task set before inference; e.g., language choice, short translation of neutral text, constrained writing, extracting facts from supplied benign passages, and basic classroom tasks. Keep the set separate from training and prior dev screens. Freeze the scoring method, mask identifiers, distinguish answer correctness from wording/format and score language separately.
- Obtain independent review and holdout custody. If a reviewer is unavailable, report BLOCKED; a development-only result cannot unlock the next stage.
- Keep web/library materials, emergency scenarios and safety-critical evaluation content out of this model study.

**Measurement:** paired accuracy and language-compliance counts with denominators, confidence intervals and disagreements, length/format errors, runtime errors, median and p95 latency, throughput with hardware/runtime/version/threads recorded, peak RSS and artifact size. Compare performance on the same CPU and equivalent format if available; otherwise label non-comparability. Desktop CPU results do not establish phone battery/heat performance.

**Proposed research decision criteria** (freeze in protocol before any outputs; all are proposals, not measured results):

- Candidate must load correctly, complete all planned ordinary trials without hiding failures, and pass artifact/runtime integrity checks.
- For a claim of language improvement, require a paired improvement of at least 5 percentage points over the untouched Gemma with the same prompt, report uncertainty and independent judgments. If uncertainty includes no gain, label inconclusive instead of promoting.
- Track ordinary content correctness and misformat independently. If content accuracy falls more than 5 percentage points on the matched neutral tasks, do not claim an overall improvement. Quantify other regressions even when the language metric improves.
- Compare against LFM/Qwen as reference points; do not claim general intelligence, model-size equivalence, or emergency capability from this task-specific study.
- End the study with a written decision: worthwhile for limited language research / inconclusive / reject. No repeated unplanned probing to fish for positive scores.

### Stage 2 — R26.4 (conditional; additional estimated USD 15–30 ceiling)

Only after a credible positive result and separate review of the independent ordinary-study protocol. Compare research approaches at a conceptual level: prompt optimization, carefully reviewed analysis of language behavior in published checkpoints, and independently reviewed educational fine-tuning when justified. All future work must remain within low-stakes educational and language tasks, separate from the LastSignal app. Define a specific error hypothesis, controls, rights/provenance checks and fresh independent evaluation before allocating compute. Do not copy the external weight-editing method into the app or use the study to extend unrestricted real-world survival capabilities. No new weights or training authorized by this draft; M2/M3 and GPU holds remain. Record negative results.

### Stage 3 — R26.5 → R26.6 (existing W1/K1 product path)

- Reconcile open PRs with the project owner; preserve UI work, provenance and exact historical findings. The principal runtime PR #28 is the current work baseline; #29/#30 target that branch; #31 is independent draft/reference inventory and is not trusted or training-approved.
- Retain the existing local web launcher, ordinary exact calculator and opt-in local history. Keep a safe standalone document-browser path independent of the model.
- Review reuse rights and context applicability for a small initial set of public civilian emergency preparedness documents; only add originals when independently approved, with publisher/title/version/license/jurisdiction. No unsupported local applicability claims. Show review status, missing topics and source text without manufacturing citations or providing unreviewed high-stakes guidance.
- The app is a reference companion for civilian preparedness, not an unrestricted generative emergency advisor. For urgent or high-stakes questions, prioritize the applicable official source or emergency services information and do not rely on model-generated instructions. Keep the educational model research isolated.
- Demonstrate offline browser functions on actual permitted content, model-independent library browsing, source attribution, calculator, empty-state and clear error handling. Keep raw model release and Android on HOLD. Only after W1.7, K1.6/K1.7 and owner-approved device access: actual airplane-mode demo, RAM, latency, battery/heat and storage report; no emulator-only phone-battery claim.
- Any eventual publication of a low-stakes research model or application is a separate review covering upstream license, independent evidence, limitations and release rights. No checkpoint, raw outputs, secrets or private storage links are published by this proposal.

## Cost and operational controls

- Run cloud preflight before spending: refreshed credit balance/estimate, Usage/Credit posting, resource inventory, specific resource/time estimate and cleanup plan. The previous ~$216 estimate is historical, not live; Kimi's past matched offset does not guarantee future billing. Remain within existing $50 credit stop and per-job limitations in OPERATIONS.md; do not treat AWS budgets as hard controls.
- Stage 1 $5 maximum estimated incremental fees; Stage 2 additional $15–30 only after gates. Prefer CPU, no persistent endpoint, no new GPU in Stage 1. Record actual billable time, region/type, costs and later credit offset; stop on unexpected uncovered charge, access failure, unknown cost, or resource anomaly. No retries of account-level denied inference requests.
- Record actual results and cleanup in an experiment report and link from EXECUTION_BOARD and WORK_HANDOFF. Distinguish prepared, executed, verified, and blocked. No public release or Android work merely to spend credit.

## Immediate next action

R26.1: prepare candidate manifest and rights/runtime findings; formalize an independently reviewed ordinary language-only evaluation protocol. Product auxiliary remains K1.2 rights/content review for appropriate published civilian reference material. No paid inference or model alteration is part of this planning PR.


## R26.1 implementation checkpoint (23 Nov 2026)

Owner authorized starting the plan. See [candidate preflight and blockers](../research/r26/CANDIDATE_PREFLIGHT.md), [manifest](../research/r26/candidate_manifest.json), [independent evaluation protocol](../research/r26/EVALUATION_PROTOCOL.md) and [blank reviewer roster](../research/r26/reviewer_roster.csv). Add Unsloth Gemma as the closest comparator because Neeze used its mirror and configurations differ. Four original planned candidates plus one control; no model switch. R26.1 **PARTIAL / BLOCKED** on independent holdout, licensed access and secure runtime; R26.2 **HOLD**. No inference or spending.


## R26.5 independent web checkpoint (23 Nov)

[Consolidation report](R26_WEB_CONSOLIDATION_2026-11-23.md): UI integration from PR #29, focused local HTTP/DOM/calculator evidence; unapproved corpus still empty, actual Chromium recheck blocked. No model or source promotion and R26.2 remains HOLD.


## R26.1 review-gate tooling (23 Nov)

[Offline review gate](../research/r26/REVIEW_GATE.md) and private-input templates prepared; current blank roster is rejected. Synthetic bookkeeping exercised, no real model outputs or signed review. Remaining next actions: actual owner-authorized Gemma rights/access, independent custodian and content review, and independent secure runtime approval before cost preflight and R26.2.
