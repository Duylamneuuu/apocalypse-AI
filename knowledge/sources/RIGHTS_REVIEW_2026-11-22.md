# K1.2 — first document-specific rights review docket

**Checked 2026-11-22 (Vietnam time). Status: agent metadata review; 0 approved documents and 0 retained original passages.** This is the next step after the link catalog, not approval to bundle or use a publisher's material for model context/training. No AWS compute, PDF copyright text, model change or Android work was needed.

## Priority candidates (directly opened public sources)

| ID | Exact publisher source | Language / jurisdiction | Evidence | Proposed review scope only |
|---|---|---|---|---|
| NEMA-VI-PLAN-001 | [Make a Plan PDF Template in Tiếng Việt (Vietnamese)](https://getready.govt.nz/assets/Uploads/documents/preparedness/make-a-plan/make-a-plan-template-vi-sep23.pdf) | Vietnamese / New Zealand | PDF opened and rendered as 8 pages; public link from [publisher resource directory, page 2](https://getready.govt.nz/prepared/resources?ResourceType=128&Topic=169&start=20). File name includes `sep23`; publication date and exact bytes/hash not verified. | Only nontechnical blank household contact and planning headings after exact-page review. Never import a filled form, full guide, local phone numbers, medical instructions or utility-operation details. |
| NEMA-PLAN-EN-001 | [Make a plan](https://getready.govt.nz/prepared/household/make-a-plan) | English / New Zealand | Original HTML opened; no reliable last-updated date observed. | Household coordination and reviewing plans, not linked guides or operational instructions. |
| NEMA-INCLUSION-EN-001 | [Tailor your plan](https://getready.govt.nz/prepared/household/tailor-your-plan) | English / New Zealand | Original HTML opened; no reliable last-updated date observed. | General inclusion and accessibility planning only; no medical, evacuation procedure or linked-document text. |

These three records have been added to the existing **link-only** app catalog (22 total, 17 direct-open and 5 previously blocked). The two English pages and the Vietnamese form are related materials, not three independent factual sources. They all remain `LINK_ONLY_PENDING_REVIEW` and `NOT_INDEPENDENTLY_REVIEWED`. The catalog requires Internet to open the publisher links. The approved original-context directory remains empty.

## Rights evidence and exact restrictions

1. [Get Ready — About this site, Copyright and licensing](https://getready.govt.nz/about-this-site): the New Zealand National Emergency Management Agency (NEMA) declares a default CC BY 4.0 International licence for Crown-owned materials on the site, subject to item-specific exceptions. Logos, design elements, trademarks and third-party materials are not blanket-cleared. [CC BY 4.0 terms](https://creativecommons.org/licenses/by/4.0/) permit reuse subject to credit, licence link and indication of modifications; do not imply endorsement. The source page and relevant document edition must be confirmed on the review date.
2. [NEMA Media Library asset 437447](https://media.nema.govt.nz/asset-page/437447-vietnamese-household-preparedness-plan) identifies a Vietnamese household plan PDF with individual CC BY 4.0 licence, release 2024-08-13, update 2025-01-06. The site's download link returned 404 in the research tool, but the **separate public Get Ready resource directory** provides an actual openable Vietnamese PDF above. Similar names and size are not proof these are identical bytes/editions; do not merge attribution or assert exact asset identity. [Media Library terms](https://media.nema.govt.nz/terms), sections 4.1–4.4, also describe licence-specific restrictions and AI training/fine-tuning/testing restrictions absent permission. Do not use either candidate for model training/testing. Have a human rights reviewer explicitly decide whether exact selected public material is permitted for manual offline browse and separately any AI citation/context use. No licence or reviewer claim has been written to the approved manifest.
3. LastSignal has a worldwide audience. The Vietnamese PDF is localized for a New Zealand audience and includes jurisdiction-specific information and sensitive blank fields; its language does not make it universally applicable. Do not copy country-specific contacts, advice or personal data into a generic global reference, or present a New Zealand publisher as any other local authority. Any future selected original/translation needs independent review of the intended jurisdiction and applicable local context, rather than Vietnam by default. No auto-translation of safety-related material.

## Deferred alternatives — metadata only; do not load or add to the app now

| Candidate | Publisher evidence | Reason deferred |
|---|---|---|
| [Emergency plan (Vietnamese)](https://www.publications.qld.gov.au/dataset/preparing-your-household-for-disasters-vietnamese/resource/d642b9f0-db06-4a45-92a0-7e101e8dd0fe) | [Queensland Government collection](https://www.publications.qld.gov.au/dataset/preparing-your-household-for-disasters-vietnamese) states CC BY 3.0; search index reports resource-level licence and 2018 date. | Direct resource page requires a browser verification challenge; no original PDF opened. Stop at access boundary. Australian localization and currency need review. |
| [Check your neighbours (Vietnamese)](https://www.publications.qld.gov.au/dataset/preparing-your-household-for-disasters-vietnamese/resource/951a2516-98f7-4318-b2d1-c0dc91ba3df4) | Same publisher collection lists it under CC BY 3.0. | Direct resource page returns verification challenge; exact resource licence, PDF and date unverified. |
| [Tune into warnings (Vietnamese)](https://www.publications.qld.gov.au/dataset/preparing-your-household-for-disasters-vietnamese/resource/3cf60b20-ef29-4ebd-bb12-f0a1f2866961) | Direct resource metadata opened; CC BY 3.0, data last updated 2018-11-10. | Original PDF not opened; Australia-specific warning references and age mean local applicability/currentness unresolved. |

The previously blocked FEMA PDFs remain link-only; no access workaround. Other 12-topic candidate rights/safety gaps remain as recorded in the coverage matrix. No broad corpus or topic-level review claim is made from these planning documents.

## Per-document handoff to human reviewer

Start with NEMA-VI-PLAN-001. Independently obtain the exact public PDF via its documented publisher link and work with a private review copy if rights allow. Check the file's own licence/notices, edition, attribution and exclusions; record exact file SHA256, page/heading scope and the reason for retaining only those portions. For source review, separately confirm language, applicability/country and date; exclude sensitive or operational/high-stakes content, personal information and misleading context. Record human reviewer names, URLs to evidence, review date, and distinct decisions for offline manual browse vs model-context use. Any uncertainty keeps the item as a link. Do not copy logos/photos/embedded third-party materials. Do not use content for model training/testing.

Only after the required human rights and independent content/localization review with actual evidence may the selected permissible original text be passed through the existing [approved corpus contract](../approved/README.md). If no approved material exists, `/library/documents` remains empty and Auto AI receives no source passages. A `CLEARED_PER_DOCUMENT` field must never be filled merely from this docket.

## Verification

- 95/95 local Python regression tests PASS, including metadata-only HTTP endpoint and exact publisher-host rejection of lookalikes. 8/8 existing Node calculator groups PASS; existing client DOM smoke PASS. Browser integration assertions updated for 22 candidates, filtering the three new links, explicit source-country caution and exact Vietnamese PDF link. Hosted browser CI now SUCCESS; see below.
- New catalog records are links only: no original source text/download copied, no changes to the approved-loader acceptance or model input. New source host is the exact public `getready.govt.nz`; no broader domains or automatic fetch.
- Current K1.2 status: **partial, rights evidence docket prepared; blocked on per-document human/independent review.** K1.3/K1.4/K1.5 factual corpus and W1.7 full web acceptance remain open. No GPU or new experiment.

[Hosted CI #44972973233](https://github.com/Duylamneuuu/apocalypse-AI/actions/runs/44972973233) **SUCCESS** on source commit `95e4d13250474686ad43c4962a7c67caa9f87b63`, both local-web and actual Chromium (stub model) jobs. Browser assertions verify 22 link-only records, search results for NEMA and Vietnamese PDF link, source-country warning, pending review labels, and zero approved originals; no model inference or real offline publisher text validation.

## Owner's global audience clarification

See [global source metadata](GLOBAL_SCOPE_2026-11-22.md). Three NEMA links remain pending; Vietnamese source language and New Zealand publisher scope are distinct. Review for the actual intended jurisdiction, not Vietnam-only. No approvals or source text added.

## Approved contract follow-up

[Updated K1.3 schema](../approved/SCOPE_CONTEXT_CONTRACT_2026-11-22.md) now requires independent jurisdiction metadata and separate lawful ordinary-context permission. If the NEMA Vietnamese plan is approved for exact benign manual excerpts, classify its region-specific scope and keep it `MANUAL_ONLY`. Metadata is not acceptance, no original text has been retained or approved.


The blank [NEMA independent reviewer worksheet](NEMA_VI_PLAN_REVIEW_FORM.md) captures exact-file identity, exclusions, attribution and separate human decisions; no approval has been recorded.


## 22 Nov — direct source and licence cross-check

Owner authorized agent research, including TinyFish and Exa. Agent rechecked the [Get Ready copyright page](https://getready.govt.nz/about-this-site), the [exact Vietnamese PDF](https://getready.govt.nz/assets/Uploads/documents/preparedness/make-a-plan/make-a-plan-template-vi-sep23.pdf), and [NEMA Media Library terms](https://media.nema.govt.nz/terms). Get Ready states a default CC BY 4.0 for site copyright content subject to item exceptions, excluding logos and design. The Media Library is a separate platform with distinct terms, including sections 4.3, 6.3 and 6.4 on specified AI use and persistent external collections; the scope of those terms and licence precedence must be assessed for material obtained from that platform. Do not assume these separate platform terms automatically apply to the Get Ready PDF, or that the media asset and PDF have identical bytes. Exa identified a separately hosted Auckland PDF with a similar filename; byte identity not established. The Vietnamese PDF itself includes New Zealand-specific telephone information and operational details: a Vietnamese language label does not establish global applicability. No PDF bytes retained or hashed, no independent reviewer or real rights approval recorded. This is agent research, not legal advice, a factual certification, or independent human review. The previous handoff overemphasized requiring the owner personally: source research can and should proceed autonomously; independent review remains a release gate in this repo. Next: verify exact file identity and item-level notices through authorized access, then assemble a precise bounded review proposal without claiming approval.


[Page-level agent proposal](NEMA_PAGE_REVIEW_2026-11-22.md) records all eight visual pages, selection and exclusions, stale-render caveat and remaining review gates. No original imported or approved.
