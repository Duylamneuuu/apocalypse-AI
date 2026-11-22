# K1.3 — global source scope and separate AI-context rights contract

**Scoped implementation complete on synthetic fixtures, 22 Nov. Actual approved offline corpus still 0 documents / 0 passages.** This is a defensive metadata/provenance change; no model changes, new source text, new auto-ingestion permissions, hazardous content, AWS compute, Android or release.

## Why

A worldwide audience and Vietnamese priority do not mean a source applies everywhere. A grant to read/copy a document offline does not itself establish permission or appropriateness to put it into an AI model's prompt. The existing approved pack had rights, factual review and language but no machine-enforced scope or context-use distinction.

## Contract and routing

- The approved manifest now requires a publisher region, separate reviewed scope kind/regions, human review evidence, reviewer, bounded scope note and explicit context use. Region codes are structural, not proof of geographic/legal validity; `GENERAL_INFORMATION` is not worldwide certification. Missing/stale schema fields cause a fail-closed startup error. No real documents currently need migration.
- `MANUAL_ONLY` sources may be shown in the original-library catalog/search after actual review but have no entry in the AI-context index. Region-specific sources must be manual-only; no guessed user location or implicit global applicability.
- Existing optional context pathway is additionally restricted to explicitly reviewed ordinary/general information with separate context permission/evidence. No context for manual-only or region-specific entries. The fixed guard runs before AI context lookup. The loader enforces record shape, not factual or licensing truth; actual independent human approval necessary. No real source has received context approval.
- Scope labels appear in original documents/search and in citation tooltip; link-only metadata remains separate and excluded from both original indexes. No location, external HTTP or extra model calls.
- [Contract schema and migration note](README.md). For the pending NEMA VI plan, region-specific scope would mean manual browse only *if actual rights and independent content/localization reviewers approve exact retained benign excerpts*. Do not copy it now.

## Verification

102/102 Python regression tests PASS: missing/global scope claims rejected, separate context-rights and reviewer required, regional/manual-only source searchable but never submitted to loopback model, fixed guard preempts context query. 8/8 Node arithmetic groups, existing DOM and syntax tests PASS. Real Chromium E2E updated with two ephemeral synthetic (non-real, ordinary text) documents: region-specific manual-only visible/searchable and absent from AI request/citation, general separately reviewed-by-fixture context still works. Hosted CI completed SUCCESS.

K1.3 schema is ready for reviewer-approved originals, not actual document ingestion; K1.2 remains PARTIAL/blocked on actual independent review, K1.4/K1.5 actual corpus and W1.7 still open. Keep all experiment, Android and release holds.

[Hosted CI #44974326624](https://github.com/Duylamneuuu/apocalypse-AI/actions/runs/44974326624) **SUCCESS** on source commit `70a82f5af25a052fd521e28da52ae4d97c3863b3`, local-web and actual Chromium (stub AI) jobs both passed. Two synthetic ordinary documents: region-specific manual-only source searchable with scope label, absent from localhost model request and cited sources; separate general ordinary context fixture still cited. No real document, model inference or device result.
