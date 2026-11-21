# K1.1 — Source coverage and offline redistribution rights (web-first)

**Status (2026-11-21): STARTED AS SOURCE/RIGHTS INVENTORY, NOT A COMPLETE LIBRARY.** The 25 existing \`knowledge/v1/facts.jsonl\` cards are unreviewed AI-written summaries; they are NOT original or independently source-reviewed offline documents.

The machine-readable [coverage_v1.json](coverage_v1.json) enumerates 12 domains required for LastSignal's first meaningful offline reference pack. Every domain is deliberately \`NOT_READY\` until real original passages, rights, citations and review evidence exist. It does not claim that copyright/source verification has been completed.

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

\`\`\`json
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
\`\`\`

For every offline passage, store \`document_id\`, \`section_id\`, original page/heading, source revision and SHA256. Retrieval must cite these **actual retained source passages**, not merely arbitrary summary URLs. Human/source review must distinguish verified factual meaning from interpretation or AI paraphrase.

## Work order

1. From each of the 12 domains, identify authoritative current source documents and check license/copyright **for each exact document**. Prefer Vietnam-applicable materials; localize from English responsibly.
2. Mark status \`CLEARED_FOR_OFFLINE\` **only with exact rights basis and any obligations**; otherwise \`LINK_ONLY\` or \`PENDING\`.
3. Download and parse cleared documents/text; do not commit binary assets or entire copyrighted manuals without verified permission.
4. Review high-risk facts against source sections, preserve original claims and dates, and record coverage gaps.
5. Implement source/section retrieval and browser library; test absence, wrong citations and outdated materials. Track W1 and K1 in [Execution Board](../../docs/EXECUTION_BOARD.md).

**Target is trustworthy coverage across 12 domains, not a fabricated number of downloaded pages.** Some sources may be link-only and thus cannot support an offline claim; find rights-cleared alternatives rather than silently caching them.
