# AI Tận Thế — two deliverables, model-first

**Product decision — 2026-11-21.** This is a fun, lightweight Vietnamese-led offline AI experiment. It has TWO outcomes built in parallel, with the **AI model as the main product**, not merely a search interface for documents.

**Owner clarification (2026-11-22): global product, Vietnamese-led.** LastSignal is intended for people worldwide; Vietnamese is a priority language, not an audience restriction. Keep Qwen V2 primary and the English-first Lite candidate pending evidence. Language and publisher jurisdiction are separate; do not imply any source applies worldwide or to a user's location without independent contextual review. Default to an all-regions catalog, no geolocation or inferred jurisdiction. Review applicable local context, not just Vietnam. This does not change web/library-first priority or independent review, training, device and release gates.

## Deliverable A — independent offline model

- Working base: **Qwen3-0.6B** (do not switch to a much larger model by default). It is a fine-tune of Qwen, **not a foundation model trained from scratch**.
- Desired behavior: Vietnamese natural-language conversation about hypothetical loss of infrastructure, offline constraints, prioritizing resources, planning, general reasoning, and stating uncertainty.
- Training loop: diagnose model failures; curate targeted, independently reviewed training examples; LoRA fine-tune; evaluate using *unseen* benchmarks; retain versioned adapters and comparisons.
- Offline distribution target: an independent model artifact (LoRA adapter first, then optionally merged/quantized GGUF) with clear setup steps, tests, caveats, base-model attribution, provenance and license notices.
- **Do not claim zero errors**, emergency reliability or comprehensive survival expertise. Accuracy improves through testing; hard-risk failure examples stay visible for research.

## Deliverable B — Android app (AI + optional local library)

- Bundle or load the **same model** locally. It must be usable without Internet after installation and downloads.
- Chat and reasoning are handled by the model. Local references support harder factual questions. Users should not have to manually search long PDFs.
- Three interface modes (planned; NOT implemented yet):
  1. **AI-only** — model answers based on weights and given context, explicitly labeled as unsourced if no source was used.
  2. **Auto / AI + library (default)** — route relevant questions through an offline retrieval layer, show source snippets/citations, let model explain/reason over them; gracefully handle no matching source without inventing evidence.
  3. **Library** — browse/search local documents directly when user wants exact source text.
- **High-risk questions:** preserve the existing experimental safety gate. For water/food/medical/electrical/CO risks, favor source-backed caution and uncertainty over confident fabricated advice. This is not a certified safety mechanism.
- License and redistribution audit required for any actual third-party document text embedded in an APK.
- Measure real Android RAM, app/model size, loading, token/s, heating, battery and airplane-mode behavior. Android skeleton in `android/` is **not** a working APK and has not been device-tested.

## Repository strategy

**For now keep ONE private GitHub engineering repository** `Duylamneuuu/apocalypse-AI`:
- `model/`: model-focused instructions, model-card draft, releases/packaging plans
- `experiments/`: LoRA fine-tuning, inference evaluations, metrics and runbooks
- `benchmarks/`: frozen holdouts and scoring tools — never train on holdout
- `data/`: provenance-reviewed datasets (prototype data remain clearly labeled)
- `android/`: app/runtime/UI and model integration
- `knowledge/`: optional local knowledge store/retrieval
- `docs/`: decisions, costs, open issues, AI handoff and evidence

**At release time** publish the model weights/adapter/model card in a separate **Hugging Face model repository** (not automatically another GitHub repository). Publish an Android app/release separately once tested. The base `Qwen/Qwen3-0.6B` currently lists an Apache-2.0 license; verify the exact base revision, retain attribution and LICENSE/NOTICE requirements, and audit data/knowledge licenses before publication.

Official references: https://huggingface.co/Qwen/Qwen3-0.6B , https://huggingface.co/docs/hub/model-cards

## Immediate priorities

1. Complete factual error taxonomy and review **all** EXP-002 100 cases, particularly high-risk failures (35-case partial review exists). Verify benchmark labels/sources; **do not train on holdout**.
2. Write a data improvement plan: 0.6B-focused, sourced VI training examples addressing recurring patterns (uncertainty, water salinity, safety warnings, GPS-vs-network and reasoning). Keep a clean validation split.
3. Improve **model as an independent downloadable artifact** with a reproducible inference harness and baseline comparison, using only bounded GPU jobs that satisfy `docs/OPERATIONS.md`.
4. Continue Android local inference tests and app/document hybrid design in parallel. Do not require an Android APK before making model releases ready.
5. Prepare reproducible model card, base attribution, changelog and a license audit. Public release of the experimental model must be labeled research-only until dangerous responses are addressed.

**Success is two deliverables:** downloadable model + an Android app using it, not a document-only app.

## Working arrangement

The owner delegates routine research/coding/testing through connected ChatGPT plugins, and may hand difficult desktop/GUI tasks to ChatGPT Work. **Commit all meaningful decisions/progress to this GitHub repository each working session**, update `docs/WORK_HANDOFF.md`, and give direct GitHub links and blocker statements. Never claim a desktop or Android test happened without real evidence.
