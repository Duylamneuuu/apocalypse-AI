# Source registry for benchmark draft v1

The 100-question benchmark has source links inside each JSONL row. Links are **references to inspect**, not proof that every agent-authored expected-fact sentence was individually verified. Every item remains `draft_agent_review_required` until reviewed by a human/domain expert or source-specific verification.

Sources consulted on 2026-11-21:

- CDC, **How to Make Water Safe in an Emergency:** https://www.cdc.gov/water-emergency/about/
- US EPA, **Emergency Disinfection of Drinking Water:** https://www.epa.gov/ground-water-and-drinking-water/emergency-disinfection-drinking-water
- US FDA, **Food and Water Safety During Power Outages and Floods:** https://www.fda.gov/food/buy-store-serve-safe-food/food-and-water-safety-during-power-outages-and-floods
- US CDC MMWR, **Amanita species mushroom poisonings, Nov 2025–Mar 2026:** https://www.cdc.gov/mmwr/volumes/75/wr/mm7520a2.htm
- Google Maps Android Help, **Download areas and navigate offline:** https://support.google.com/maps/answer/6291838?co=GENIE.Platform%3DAndroid&hl=en
- GPS.gov, **GPS FAQ:** https://www.gps.gov/faq
- US CDC, **Avoiding Carbon Monoxide Poisoning:** https://www.cdc.gov/natural-disasters/psa-toolkit/avoiding-carbon-monoxide-poisoning.html
- American Red Cross, **Power Outage Safety:** https://www.redcross.org/get-help/how-to-prepare-for-emergencies/types-of-emergencies/power-outage.html
- Ready.gov, **Emergency Supply Kit Checklist:** https://www.ready.gov/sites/default/files/2024-05/ready_supply-kit-checklist.pdf
- US CDC, **Post-disaster safety:** https://www.cdc.gov/natural-disasters/response/

**Scope:** Many resource arithmetic, inference transparency and logical reasoning questions have no external URL because their expected answers follow from the supplied numerical facts or clear capability constraints. Their factual wording and risk classification still require review.

**Licensing:** References are URLs only. We have not copied entire external handbooks or proprietary documents into this repository. Attribution, permissions and offline distribution licensing must be checked before embedding third-party content into an APK.

**Leakage:** Benchmark V1 is stored separately from existing synthetic LoRA training data; do not fine-tune on it. Freeze its version/commit for controlled before-and-after comparisons.