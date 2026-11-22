# Global audience / source catalog scope — K1.7 scoped UI and K1.2 review metadata

**Owner clarification (2026-11-22): global product, Vietnamese-led.** LastSignal is intended for people worldwide; Vietnamese is a priority language, not an audience restriction. Keep Qwen V2 primary and the English-first Lite candidate pending evidence. Language and publisher jurisdiction are separate; do not imply any source applies worldwide or to a user's location without independent contextual review. Default to an all-regions catalog, no geolocation or inferred jurisdiction. Review applicable local context, not just Vietnam. This does not change web/library-first priority or independent review, training, device and release gates.

## Current catalog (22 metadata records, not 22 verified offline documents)

| Publisher-region label | Linked sources |
|---|---:|
| United States (US) | 18 |
| New Zealand (NZ) | 3 |
| Product/service documentation (PRODUCT, not worldwide clearance) | 1 |

| Observed source language | Linked sources |
|---|---:|
| English (en) | 16 |
| Vietnamese (vi) | 1 |
| Not verified (und) | 5 |

The five blocked source documents are explicitly `und` even if their titles are English. The NEMA Vietnamese plan is a **New Zealand** source, not a Vietnam government document. These are metadata observations from the earlier checked URLs, not a complete global source distribution or verification of geographic coverage. `applicability_review` is always `NOT_REVIEWED`; publisher-region is not applicability. Do not treat PRODUCT as global approval.

## Implementation and boundaries

- Existing `/library/source-catalog` remains local link metadata only. Every record adds `publisher_region`, `source_language` and unreviewed applicability. Exact publisher-host mapping rejects false region labels, restricted language enum rejects a guessed original language for blocked sources, and any claim of reviewed/global applicability fails closed. No source text or auto-context changes.
- Browser link catalog defaults All / All, allows separate language and publisher-region selectors and combines them with text search. Individual cards label country/source language, retain pending rights/content and show unreviewed applicability. Filters hide in original/draft views and reset when opening the catalog. No IP, GPS, cookies or location preference is inferred or persisted. Opening external links still needs network; no server prefetch.
- Neutral warning: source language and publishing region do not establish applicability; check local information. This replaces the former Vietnam-only warning; the UI is still Vietnamese-first, not a finished full multilingual interface.
- [K1.2 rights docket](RIGHTS_REVIEW_2026-11-22.md) remains unresolved; source-specific human rights/content/localization review is required before selecting exact original passages. Require reviewer-defined intended jurisdiction and relevant locale limits in future approved data contract before ingesting any new real original. No approved corpus today; do not turn metadata into LLM context.

## Evidence

97/97 local Python tests PASS, including false region/global-approval and blocked-language rejection. 8/8 Node arithmetic groups, Node client DOM smoke and JS syntax PASS. Real hosted Chromium regression added for All defaults, NZ three results, NZ+VI one result, US+VI empty, unknown language five results, existing search and filter hiding in approved view; CI completed SUCCESS. No actual model inference or AWS compute, no external source copying, no Android work.

[Hosted CI #44973721594](https://github.com/Duylamneuuu/apocalypse-AI/actions/runs/44973721594) **SUCCESS** on source commit `925db53185def88b6af69b5f473781250568a27b`; local-web and real Chromium (stub AI) jobs both passed. Browser tests verified default All/All, NZ=3, NZ+VI=1, US+VI=0, unknown=5, search, displayed labels and applicability warning, and hidden filters in approved view. This is metadata/UI verification only, not approved original documents, model accuracy or full multilingual app.

## Later K1.3 scope gate

The previously pending approved-source scope contract is implemented: [scope and context-use schema](../approved/SCOPE_CONTEXT_CONTRACT_2026-11-22.md) and separate manual/context index. Region-specific sources remain manual-only regardless of source language. No actual approvals or content; review gate remains.
