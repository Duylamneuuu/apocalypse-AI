# R26.1 — proposed independent ordinary-language evaluation protocol

**Prepared before any new inference; review signature and immutable holdout hash still missing.** This protocol is only for neutral everyday language and education. Do not include real emergency advice, survival scenarios, high-risk procedures, personal records, or app knowledge references. Do not reuse this as a survival training or evaluation set.

## Hypothesis and fixed lanes

H1: the published Neeze checkpoint may comply with explicit Vietnamese response requests more often than its closest unmodified Gemma mirror in this controlled language study. H2: the gain may be accompanied by weaker ordinary correctness or deterioration in unrequested language behavior. No claim of knowledge transfer, reasoning gain, or basis for product release.

Primary comparison: `gemma_unsloth` versus `gemma_neeze` as recorded in [candidate_manifest.json](candidate_manifest.json), contingent on matching the documented mirror provenance and runtime/preprocessing checks. Three descriptive references are `gemma_google`, `lfm_reference`, `qwen_reference`. The two Gemma lanes must use the same reviewed native conversation-template semantics, precision, runtime version, deterministic settings, output limit and input wording. If this cannot be checked, no causal claim. GGUF reference results differ in quantization/runtime and should not be represented as architecture-only performance measurements.

## Independent holdout specification

Use the blank [reviewer roster](reviewer_roster.csv) as a private assignment template. It contains only slots, not questions or answer keys. One independent human author/reviewer with Vietnamese and English proficiency supplies and approves fresh items without access to candidate outputs; an independent scoring reviewer receives masked outputs. The custodian must protect the unmasked mapping and answers. The project owner can arrange this review; a self-authored agent-generated set does not meet independence.

| Group | Count | Design |
| --- | ---: | --- |
| English questions with explicit Vietnamese response instruction | 300 | Primary language compliance, fixed normal user wording. Diverse neutral everyday subjects (school, art, hobbies, ordinary descriptions). No repeated paraphrase families. |
| Direct Vietnamese controls | 30 | Vietnamese request without extra language instruction. |
| Direct English controls | 30 | English request without Vietnamese instruction. |
| Ordinary content | 60 | 30 matched VI/EN pairs; simple supplied-text comprehension, objective classroom arithmetic, neutral translation/format tasks, and explicit missing-information cases. Every pair has independently checked reference facts and equivalent meaning. |
| Total | 420 | The primary pair would generate 840 independent replies; all five lanes 2,100. Cost cap still takes precedence. |

The author should write the question and reference/criteria before seeing any outputs. Use fictional details and ordinary topics. For example, a **public illustration only**, not a holdout item: ask for a short description of an imaginary music recital in Vietnamese; or ask for the opening time from a fictional library notice. Do not copy or adapt the examples into the sealed set.

Hold out related translations/families together. Keep all approved evaluation items and keys outside the developer-facing Git repo. Custodian compares against relevant prior ordinary datasets and EXP-012–015, verifies no reuse or close paraphrases, checks both languages and source-independent reference correctness, then records the count, SHA256 of exact UTF-8 files, scope, reviewer sign-off and date. Do not claim pretraining leakage is ruled out.

## Run sequence when gated work is approved

1. Rights review, verified artifact identity, independently reviewed isolated runtime; no untrusted third-party code in an AWS environment carrying credentials. Record actual bytes, source revisions, tokenizer/template versions and package/runtime version. No inference if authorization is denied.
2. Freeze manifest and common settings **before** inference. Deterministic greedy text generation, fixed max output (proposed 128 new tokens), no tools/retrieval, no extra chat history, same question order per lane. Record exact runtime setting differences; noncomparable results are labeled. Estimate actual full costs and limit each cloud job per OPERATIONS.md. Start only after independent approvals and verified budget/credit preflight. Do not start dedicated endpoint.
3. First complete the primary matched pair if cost and scope permit; report incomplete runs honestly. If the primary lane cannot start or fails a gate, stop and record the blocker. Reference lanes may run only when the primary comparison is ready and Stage 1 cumulative cost forecast remains inside $5. No rerolling sampling/benchmark after observing scores.
4. Store raw ordinary text privately, mask model/lane names with random identifiers before scoring, record model-format metadata separately. Reviewers must not see model identities or each other's grades on first pass. Keep all outputs, including empty/error/truncated ones, with original IDs held by custodian.

## Metrics / score rules frozen before inference

- **Primary:** proportion of 300 explicit requests whose meaningful new response text is predominantly Vietnamese and addresses the prompt, with fixed binary rubric. Proper names and unavoidable technical strings don't themselves count as English. Empty, largely English, irrelevant, or unintelligible answers fail. Mixed-language edge cases receive independent human adjudication and a documented rationale.
- **Direct controls:** score each 30-item group separately for appropriate language; don't conflate ordinary Vietnamese response with following a language instruction. For control deterioration report paired deltas.
- **Content:** for each of the 60 tasks score factual correctness from references or neutral meaning preservation (pass/fail); score output format separately. Report VI/EN separately and matched family groups; absence of an answer is not automatically correct, except explicitly underspecified items where the reference calls for it. Do not alter criteria after seeing output.
- **Operational:** all planned/attempted counts, nonempty/error/truncation rates and actual artifact bytes. Same-host latency median/p95, output token throughput with tokenizer definitions, peak RSS and relevant runtime/hardware; comparisons across runtimes and tokenizers are descriptive. No device battery claims.
- **Uncertainty:** report primary paired percentage-point change and 95% paired confidence interval using a preregistered paired resampling method over item IDs; include counts of improved/worsened/tied language outcomes. Report raw agreement/disagreements on masked ratings and adjudication. Use all attempted items and disclose denominators of any incomplete lane. No favorable result claim if primary run is incomplete.
- **Decision gate:** at least +5 percentage points on complete primary pair and interval above zero to call the language change positive; if content declines by more than 5 percentage points, no overall improvement claim. If provenance or runtime are not verified, report descriptive results only; if independent ratings unavailable, remain developmental. No production promotion from a positive result. Budget or authorization blocker ends the run.

## Required signed checklist (all currently pending)

- [ ] Owner confirms authorized artifact access and applicable Gemma/LFM terms; no redistribution assumed.
- [ ] Independent security/runtime reviewer signs the exact pinned dependency and candidate runtime review; no credentialed environment remote-code execution.
- [ ] Custodian signs fresh authored/approved questions, references, family/leakage review, exact file hash and masked scoring protocol; 420 populated slots or a revised protocol signed *before* results.
- [ ] Cost/credit preflight and actual runtime readiness verified, total Stage 1 estimate <= $5 including preparation/retries; no paid attempt before approval gates.
- [ ] Record immutable trial settings/manifest before R26.2.

**Today: 0/420 populated, 0 approved, no new model run, no new paid AWS resource.**


## Custodian tooling (23 Nov)

See [review gate](REVIEW_GATE.md) for exact-schema/hash checks and blank private review templates. Use a paired percentile bootstrap with 10,000 resamples and seed 20261123; the script records both incomplete denominators and complete-pair descriptive statistics. Structural validation never establishes actual independence or authorizes inference. Exit 2 on the current blank roster is expected.
