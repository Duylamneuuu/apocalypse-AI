# Product brief — AI Tận Thế / LastSignal

## Purpose

An independent **Vietnamese-oriented, compact offline AI model** (default Qwen3-0.6B fine-tune) plus an **offline Android app** which runs the model and can retrieve a local, reputable survival reference pack. This is a fun technical experiment, not a game and not a rescue-certified product.

## Deliverable 1 — independent model (main focus)

Improve the small model through iterative Vietnamese training, source-reviewed examples and fair evaluation of unseen questions. Publish model weights/adapter with a model card, attribution and limitations on **Hugging Face** when useful. The project fine-tunes Qwen; it must not pretend to have trained the original foundation model from scratch. Do not unnecessarily switch from 0.6B: prioritize speed, size and widest practical device compatibility.

## Deliverable 2 — Android app

Run the same AI **locally with no server**. The app supports AI-only answers, automatic local knowledge retrieval with relevant source links, and direct manual browsing of the library (the latter two are **planned features**, not yet shipped). AI remains the conversation/reasoning engine; documents improve the factual grounding of difficult questions.

## Product behavior examples

- For calculations and everyday hypothetical planning: the AI can reason from user-supplied facts without consulting a document.
- For water contamination, unknown foods, medical/electrical/CO hazards: the app should prioritize verified local references and uncertainty; avoid confident unsafe answers. This is a research target, not a claim of complete safety.
- If no suitable local reference exists, the AI may still answer general noncritical questions, but must not fabricate sources or live data.

## Measure success separately

**Model:** comparison vs untouched Qwen3-0.6B, Vietnamese fluency, factual correctness, uncertainty handling, reasoning, persistent failures, weight size and reproducibility.

**App:** offline after setup, latency/throughput, RAM, storage, heat/battery, reliable local retrieval with source visibility, and real Android device test.

Current EXP-002 produced 100 base + 100 LoRA outputs but revealed serious unsafe facts; neither those outputs nor the existence of a safety rule constitutes a reliable survival tool. See `experiments/exp002/EVALUATION.md`.

See `docs/DUAL_TRACK_ARCHITECTURE.md` for full roadmap and `docs/WORK_HANDOFF.md` for agent continuity.
