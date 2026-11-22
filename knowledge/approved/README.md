# Approved offline reference corpus — K1.2–K1.4

**CURRENT STATE: 0 approved documents / 0 original offline passages.** No actual publisher text is included here. This directory contains *instructions only*, not a safety-verified corpus.

The pre-existing 25 `knowledge/v1/facts.jsonl` cards are **assistant-authored drafts**, not trusted original passages. Those remain separately viewable in the UI. The web app's **Auto AI + documents** mode can only feed separately approved ordinary/general-context passages from this folder into the model's cited-context field. Manual browsing approval is insufficient.

## Offline corpus contract

Provide exactly two UTF-8 JSONL files **only after individual human review of the exact content and rights**:

**`manifest.jsonl`:** one JSON record per approved document with:

```json
{
  "document_id": "EXAMPLE:DOC-1",
  "topic": "supplies_planning",
  "title": "Exact publisher document title",
  "publisher": "Publisher name",
  "source_url": "https://publisher.example/document",
  "language": "vi",
  "rights_review": "CLEARED_PER_DOCUMENT",
  "permissible_offline_copy": true,
  "rights_evidence_url": "https://publisher.example/license",
  "rights_verified_by": "name-of-human-reviewer",
  "source_fact_review": "INDEPENDENT_REVIEWED",
  "fact_review_evidence": "link-to-documented-factual-review",
  "fact_reviewed_by": "name-of-independent-reviewer",
  "publisher_region": "NZ",
  "applicability_kind": "REGION_SPECIFIC",
  "applicability_regions": ["NZ"],
  "scope_note": "Reviewer-written applicable-jurisdiction limitation; not global certification",
  "scope_review": "INDEPENDENT_REVIEWED",
  "scope_review_evidence": "link-to-documented-applicability-review",
  "scope_reviewed_by": "name-of-independent-scope-reviewer",
  "context_use": "MANUAL_ONLY"
}
```

**`passages.jsonl`:** one record per original retained, reviewed passage:

```json
{
  "passage_id": "EXAMPLE:P-1",
  "document_id": "EXAMPLE:DOC-1",
  "section": "Original page/heading/section",
  "text": "Exact legally retained passage, with any translation separately licensed/reviewed.",
  "text_sha256": "<sha256 of UTF-8 text bytes>"
}
```

These snippets are **schema examples**, not licenses or approved material. Never copy them into production unchanged. Only 12 fixed topic IDs are allowed; see `knowledge/document_library.py`.

## Safeguards and limitations

- The loader checks: **per-document rights status**, the evidence URL and reviewer, a separate factual review, document IDs, HTTPS provenance, original section, matching passage SHA256, consistent references and duplicate entries. An incomplete pack **fails closed**, rather than showing possibly unaudited sources.
- **A filled JSON field is not evidence of legal permission or actual expert review.** Reviewers must verify publisher terms, unchanged original excerpts, translation rights, date/version, embedded third-party material and local applicability. Any questionable document remains **link-only** and is not copied.
- The static test fixture uses synthetic placeholder text; test PASS means the gates work, **not** that any safety knowledge has passed review.
- Load on startup via `DocumentLibrary.load(ROOT / 'knowledge/approved')`. If both JSONL files are absent, the returned library is intentionally empty.
- The app exposes `GET /library/documents`, `GET /library/documents/<document_id>` and `GET /library/search?q=...` for genuine local passages; no model or Internet needed to browse/search those.
- Auto AI mode uses a separate eligibility index; only general non-location-specific ordinary passages with explicit separate context rights/review may enter cited model context. Region-specific and manual-only documents remain accessible for manual read/search and never enter that index. The older draft cards can be browsed separately and are NOT used to supply citations to the model.
- If nothing is approved, browser library explicitly says **0 verified documents**. The model may still respond in research AI-only style, with no false verified citations.
- Avoid publishing/packaging PDFs or copyrighted full articles merely because an official organization authored them. Keep downloaded source materials private until permission is established.

## Local tests

```sh
python -m unittest knowledge.test_document_library android.test_modes_http -v
node web/test_client_dom.mjs
```

Unit tests only. Actual desktop/browser and real Qwen3-0.6B GGUF inference remain W1.2 / W1.7 work; safety/permission checks need separate human review.

## Using a private review-approved corpus outside Git

The Python bridge accepts `LASTSIGNAL_APPROVED_CORPUS_DIR=/absolute/local/folder` to load your explicitly selected approved JSONL manifest and passages at process start. This avoids committing publisher materials or sensitive access links to the engineering repo. It does **not** bypass the permission, evidence and SHA256 validations.

The Chromium E2E suite sets this variable to a short-lived **synthetic fixture** directory to test actual UI/HTTP behavior; its fake reviewer names are not legal or medical approval of any real document. [CI evidence](https://github.com/Duylamneuuu/apocalypse-AI/actions/runs/44889181735).

## Separate link-only source catalog (K1.1)

The web app also browses `knowledge/sources/source_review_v1.jsonl` through `/library/source-catalog`. It contains 22 publisher link metadata records across 12 topics, not original texts or model context. The catalog works locally, but opening source links requires Internet. All candidates are pending exact rights and independent factual review. [Historical review evidence](../sources/SOURCE_REVIEW_2026-11-21.md) and [current K1.2 rights docket](../sources/RIGHTS_REVIEW_2026-11-22.md). The approved corpus remains 0 documents/0 passages until the original gate above is met.

## Global audience requirement (22 Nov)

Language is not location. Before admitting any real source, the independent reviewer must document the intended jurisdiction and local applicability limitations in the review evidence; the approved manifest/display contract now carries this explicit scope. Missing legacy fields fail closed; no blanket upgrade of existing private manifests. No automatic location inference or globally applicable claim. The link catalog now treats publisher region and observed source language independently; this metadata cannot establish permission, factual or local review. [Global source metadata](../sources/GLOBAL_SCOPE_2026-11-22.md).

## Context-use and applicability contract (K1.3, 22 Nov)

`publisher_region` records a two-letter uppercase country code (structural check, not a legal or geographic validation), `MULTI_REGION` or `PRODUCT`. `applicability_kind` is `REGION_SPECIFIC` with one or more independently reviewed country codes in `applicability_regions`, or `GENERAL_INFORMATION` with an empty list. The latter is not a universal guarantee. `scope_note`, review evidence and actual reviewer are mandatory. Language remains separate from jurisdiction; no lookup of user location.

For human-reviewed manual browsing, explicitly use `context_use: MANUAL_ONLY`; do not supply AI context approval fields. Region-specific sources are always manual-only under the current architecture. To permit **ordinary, non-hazardous general information** to enter model context, the exact selected text needs separate documented permission and independent context review; use `ORDINARY_CONTEXT_REVIEWED` with HTTPS `context_rights_evidence_url`, `context_review_evidence` and `context_reviewed_by` only if those actual decisions exist. All other or missing values fail closed. These fields provide structural gates only; they do not verify real reviewers, certify emergency accuracy or classify content. No real originals have been admitted. Do not reuse the synthetic test values as reviewer approval.

Manual search and context search use separate local indexes; the fixed conservative guard runs before context search. Scope and context-use labels are shown in the original document catalog and search result UI, and provenance is available for the already-eligible context citation. No external network or new inference, no new content. See [K1.3 evidence](SCOPE_CONTEXT_CONTRACT_2026-11-22.md).


## K1.3 local corpus structural preflight — 22 Nov

Run `python -m knowledge.verify_corpus --corpus-dir /absolute/private/folder` before independently reviewed local manual browsing. Exit 0 = `VALID_STRUCTURE` (not rights or factual verification), 1 = `INVALID`, 2 = `EMPTY` (not acceptance). The command performs no downloads/writes/model calls, checks the same loader and exact file SHA256s, rejects a missing pair, unreferenced manifest document and nonregular files, and reports aggregate counts without source text or reviewer identities. The real default pack returns `EMPTY`, 0 documents, 0 passages. Synthetic fixtures only: 108/108 Python, 8 Node groups, DOM PASS. See [first-document review worksheet](../sources/NEMA_VI_PLAN_REVIEW_FORM.md); independent human review remains required.


Hosted [CI #44975295834](https://github.com/Duylamneuuu/apocalypse-AI/actions/runs/44975295834) SUCCESS on source commit `e85411596a99f8fb3618d2bb394b0515c1fe86ee`: local-web and actual Chromium stub-model jobs both passed. This is fixture/regression verification only; the real pack is EMPTY and independent reviewer evidence is still required.
