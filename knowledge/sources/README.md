# K1.1 — Source coverage and offline redistribution rights (web-first)

**Status (2026-11-21): STARTED AS SOURCE/RIGHTS INVENTORY, NOT A COMPLETE LIBRARY.** The 25 existing `knowledge/v1/facts.jsonl` cards are unreviewed AI-written summaries; they are NOT original or independently source-reviewed offline documents.

The machine-readable [coverage_v1.json](coverage_v1.json) enumerates 12 domains required for LastSignal's first meaningful offline reference pack. Every domain is deliberately `NOT_READY` until real original passages, rights, citations and review evidence exist. It does not claim that copyright/source verification has been completed.

## Initial source-rights findings (from publisher policies)

| Publisher | Policy check | How to handle offline copying now |
| --- | --- | --- |
| **CDC / ATSDR** | https://www.cdc.gov/other/agencymaterials.html | CDC says most agency materials are U.S. public domain, but contractor/grantee/third-party/foreign-law exceptions apply. Agency attribution, nonendorsement, no substantive changes and free-original disclosure are required; watch updates. **Review each page and embedded media before bundling.** |
| **US EPA** | https://www.epa.gov/web-policies-and-procedures/epa-disclaimers | Copyright conditions vary by individual document; some uses are limited to noncommercial/research/education and commercial use may have restrictions. **Review each file, don't bulk import all EPA PDFs.** |
| **WHO** | https://www.who.int/about/policies/publishing/copyright | Many WHO publications use CC BY-NC-SA 3.0 IGO; noncommercial, attribution and translation/adaptation conditions apply, and embedded third-party items may need permission. **Verify the exact publication licence.** |
| **American Red Cross** | https://www.redcross.org/terms-of-use.html | Restrictions on scraping/reproduction/redistribution. **Link-only until permission; do not package content or copy the manual.** |
| **NOAA/NWS, FEMA/Ready.gov, Google Maps Help** | Publisher-specific policy still to audit | **Candidate link only; rights NOT cleared.** Google Maps help content is not automatically public domain. |

A link to a publisher does **not** certify that individual text is accurate for a Vietnam-specific question, is current, or may be republished. Especially avoid blindly including emergency phone numbers, medications, dosages, electrical standards or municipal alerts from another country.

## Required normalized document manifest

Each approved source should eventually have records with these fields:

```json
{
  "document_id": "publisher-unique-revision",
  "publisher": "Official organization",
  "title": "Exact original title",
  "source_url": "https://official.example/item",
  "original_language": "en",
  "published_at": null,
  "retrieved_at": null,
  "license_statement_url": null,
  "rights_basis": "explicit_public_domain_or_licensed_or_written_permission",
  "rights_verified_by": null,
  "third_party_materials_removed": false,
  "source_sha256": null,
  "offline_file": null,
  "review_status": "pending_source_factual_review",
  "topics": ["water"],
  "notes": "Do not store copyrighted content before permission."
}
```

For every offline passage, store `document_id`, `section_id`, original page/heading, source revision and SHA256. Retrieval must cite these **actual retained source passages**, not merely arbitrary summary URLs. Human/source review must distinguish verified factual meaning from interpretation or AI paraphrase.

## Work order

1. From each of the 12 domains, identify authoritative current source documents and check license/copyright **for each exact document**. Prefer Vietnam-applicable materials; localize from English responsibly.
2. Mark status `CLEARED_FOR_OFFLINE` **only with exact rights basis and any obligations**; otherwise `LINK_ONLY` or `PENDING`.
3. Download and parse cleared documents/text; do not commit binary assets or entire copyrighted manuals without verified permission.
4. Review high-risk facts against source sections, preserve original claims and dates, and record coverage gaps.
5. Implement source/section retrieval and browser library; test absence, wrong citations and outdated materials. Track W1 and K1 in [Execution Board](../../docs/EXECUTION_BOARD.md).

**Target is trustworthy coverage across 12 domains, not a fabricated number of downloaded pages.** Some sources may be link-only and thus cannot support an offline claim; find rights-cleared alternatives rather than silently caching them.

## Expanded link catalog (2026-11-23)

`candidates_expanded_v1.jsonl` adds official pages found for sudden-onset situations: water, food, fire and carbon monoxide, power, storms, shelter, communications, navigation, supplies, hygiene, and people who need extra help. Every row stays `NOT_CLEARED_PER_DOCUMENT` with `permissible_offline_copy=false`. Short `excerpt_verbatim` fields, where present, are pending quotes from US federal pages for later rights review. They are **not** loaded by the offline library and must not be shown as approved passages.

Red Cross rows are links only, with no excerpt. One Vietnam Ministry of Health / Cục Phòng Bệnh news page is included as a link, not as cleared text. A provincial police reprint that could not be opened from this environment was left out. None of this raises `original_offline_passages` above zero.

## Candidate documents found (2026-11-21, no offline copying yet)

`candidates_v1.jsonl` contains **13 distinct source-candidate records** across **all 12** planned coverage topics (11 distinct URLs because the CDC power-outage article serves two topic categories). The **first-aid** category now includes one CDC cardiac-arrest candidate, but the broader first-aid coverage (bleeding, burns, wound care and regional escalation procedures) is still a major gap and will require independent specialist/source review. Candidates cover CDC drinking water, food, carbon monoxide, power outages, hygiene; NWS flood and thunderstorm safety; GPS.gov FAQ; and Ready.gov preparedness documents.

These links were checked by public search; **individual documents are NOT cleared for offline redistribution**, translation or factual reliability. Every candidate is `NOT_CLEARED_PER_DOCUMENT`, `permissible_offline_copy=false`, with no content copied and no claims of independent expert review.

Publisher-level policy references:
- [CDC Use of Agency Materials](https://www.cdc.gov/other/agencymaterials.html): most agency information is US public domain, with contractor/third-party/international exceptions. Requires attribution, clear no-endorsement and no substantive changes and free-source disclosure. Individual page and embedded graphics need separate review.
- [NWS disclaimer](https://www.weather.gov/disclaimer): NWS pages are generally US public domain unless marked otherwise, with conditions against false ownership or implying government endorsement. NWS trademarks and third-party items can have separate restrictions. Review each exact page before packaging.
- Ready.gov PDF materials and GPS.gov text are only **candidates** until rights and document-revision details have been independently inspected.

Run structural gate:

```sh
python knowledge/sources/validate_candidates.py knowledge/sources/candidates_v1.jsonl
python -m unittest knowledge.sources.test_validate_candidates -v
```

Five validator fixture unit tests **passed locally on Python 3.13** (no network): block uncleared content import, reject counterfeit official hosts and duplicate IDs, require exact clearance evidence, and display coverage gaps. The machine validator cannot itself approve copyright, publication currency or medical facts. This effort does **not** increase `original_offline_passages` above zero.

### Source inventory addition — first aid (2026-11-21)

- [CDC — About Cardiac Arrest](https://www.cdc.gov/heart-disease/about/cardiac-arrest.html), direct official page checked and labeled `CDC-FIRSTAID-001`.
- Scope is limited to signs of cardiac arrest and emergency response. It does **not** constitute a full first-aid manual. U.S. emergency contact numbers must not be generalized to Vietnam; no dosage or medical instructions were added to the app.
- This is a **link-only source candidate pending per-document reuse/embedded-media and factual review**, not an approved offline document. The MedlinePlus copyright policy also distinguishes public-domain summary pages from copyrighted A.D.A.M. medical encyclopedia articles, so the latter are not being bundled from their URLs.

## Approved offline corpus plumbing

Source candidates in this directory are **not eligible to be served as offline original text** until individually cleared and reviewed. The separate [approved original-source corpus contract](../approved/README.md) and [index/rights gates](../document_library.py) define the format. They start with **0 original offline documents**, and existing 25 AI-written snippets stay **unreviewed**, in a different UI tab. Record real human/rights review before adding any original passages.
