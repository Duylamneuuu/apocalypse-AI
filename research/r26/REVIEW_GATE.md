# R26.1 — independent review gate tools (ordinary language only)

This is the custodian's offline bookkeeping tool for the [evaluation protocol](EVALUATION_PROTOCOL.md). It does not create questions, call a model, edit weights, determine factual correctness, certify a reviewer, or authorize inference. Do not use it for survival-domain or safety-critical data. All inputs with prompts, answers, identifiers or unmasked grades stay private and outside the Git repo.

## Steps for the independent author and custodian

1. Copy `reviewer_roster.csv` to a private location. Populate only the prompt, reference/rubric and review_status fields for every one of the 420 existing IDs; leave fixed language/group metadata unchanged. Mark `approved` only after the required independent review, including neutral scope, bilingual equivalence and checks against prior ordinary datasets. Empty reviewer roster intentionally cannot pass.
2. The custodian uses `holdout_attestation.template.json` as a blank template for real signed-off declarations. Enter the verified SHA-256 of the exact filled CSV, reviewer identifiers and date. The declarations reflect actual independent human work, not an output of this script. Do not cite the blank template as approval.
3. Run this locally (the arguments refer to private files; don't commit them):

```sh
python research/r26/review_gate.py check-holdout /private/filled.csv --attestation /private/holdout-attestation.json
```

Exit 0 means complete schema/roster, no exact normalized prompt duplication, and declarations bound to those bytes. Exit 2 means a structural or declared-review prerequisite is missing. A JSON summary contains only hashes/counts/status, never questions, rubrics or reviewer identifiers. Independent semantic review, pretraining overlap, rights, runtime, cost and other gates are outside this tool.

## Later, after authorized ordinary-only inference and blind ratings

The scoring reviewer obtains masked responses separately from the custodian. After blind review and adjudication, the custodian creates the private grades CSV using `grades.template.csv`. Exactly one record per item/lane (primary paired lanes only: gemma_unsloth and gemma_neeze). `outcome` is complete/truncated/empty/error, binary grades are 0/1. Non-content records leave content_ok and format_ok blank; empty or error cannot pass. Keep the unmasked mapping private. Fill the scoring declaration from `scoring_attestation.template.json` with actual sign-off and exact grade/holdout hashes.

```sh
python research/r26/review_gate.py score-pair /private/grades.csv --holdout /private/filled.csv --holdout-attestation /private/holdout-attestation.json --scoring-attestation /private/scoring-attestation.json
```

The script records planned/recorded/missing counts and outcome counts. Only a complete paired set (840 grades) yields primary language and separate control/content/format aggregates. It computes deterministic percentile paired bootstrap 95% interval (10,000 resamples, seed 20261123) and the preregistered descriptive numerical criterion; no favorable claim when incomplete. This is an aggregate scoring tool, not an adjudicator, a model benchmark result, a claim of causal improvement or a release decision.

## Status (23 Nov)

No private holdout or grades supplied, no independent reviewer named, zero inference. Actual Gemma rights, exact ancestry, secure runtime, artifact access and budget preflight remain separate prerequisites. The current Git branch contains only blank templates and neutral evaluation tooling.
