# R26.1 — candidate and review preflight (2026-11-23)

**PARTIAL / BLOCKED at independent holdout and artifact/runtime gates.** Owner authorized implementation of the recovery plan. This checkpoint is evidence gathering and evaluation preparation only; there are no new inference outputs, model changes, signed-off reviews or AWS resources.

## Candidate evidence

[Machine-readable manifest](candidate_manifest.json) records five lanes (four planned candidates plus one necessary matched comparator). Model byte counts below are published file metadata or historical verified artifacts, not fresh downloaded bytes. Artifact storage is not in-device RAM.

| Lane | Parameter/file size | Current evidence | Remaining blocker |
| --- | --- | --- | --- |
| Google Gemma 3 270M IT | 536,223,056 B BF16 | Official revision `ac82b4e820549b854eebf28ce6dedaf9fdfa17b3`; HF marks gated/manual | Authorized acceptance of Gemma terms, download and local checksum |
| Unsloth Gemma 3 270M IT (matched comparator) | 536,223,056 B BF16 | Revision `23cf460f6bb16954176b3ddcc8d4f250501458a9`; original weight Git blob ID matches Google listing | Verify exact parent revision with author, terms compliance and bytes; do not use mirror to bypass gating |
| Neeze Gemma VI candidate | 536,224,416 B BF16 | Revision `61df599c465049993125ae41a6a4ebef864851f3`; published LFS digest and custom runtime file identified | Independent source/dependency security review and authorized isolated runtime, no code executed |
| LFM2.5 350M | 229,312,224 B Q4_K_M | [EXP-008](../../experiments/exp008/RESULTS.md) hash matches official pinned HF tree | Revalidate actual bytes and authorized runtime at run time; license restrictions apply |
| Qwen V2 | 396,704,608 B Q4_K_M | [EXP-004 model](../../model/EXP004_CHECKPOINT.md), [EXP-005](../../experiments/exp005/RESULTS.md) historical hash/CPU run | Revalidate actual bytes and runtime at run time; research comparator only |

**What changed in the study design:** Neeze's model card identifies the Unsloth mirror as its base. The public tree lists the same weight-file Git blob for Google and the Unsloth mirror, but their chat template and tokenizer-related metadata differ. Neeze and Unsloth list the same chat-template Git blob, while the tokenizer/config files differ. The exact mirror revision used by the author is not stated in the card. Therefore use Unsloth as the proposed closest paired control, confirm ancestry and preprocessing before causal claims, retain upstream Google as a separate reference. A Google-vs-Neeze score difference alone cannot isolate the effect of the modification. Do not silently replace denied/gated artifacts with a mirror.

**Custom runtime:** HF metadata reports 268,098,176 parameters for the original and 268,098,816 for Neeze. The 640-parameter difference is consistent with the card, but does not itself prove identical remaining tensors or functionality. The pinned model card requires custom code; the pinned file was read statically, not executed. The short file imports Torch and Transformers and changes model behavior at runtime. No direct networking, filesystem or subprocess calls were apparent in this one file, but this is not a dependency/weight/security audit. It remains blocked from execution in credentialed AWS. No assumption of GGUF conversion equivalence.

## Rights and runtime sources

- [Google pinned model metadata/tree](https://huggingface.co/api/models/google/gemma-3-270m-it/tree/ac82b4e820549b854eebf28ce6dedaf9fdfa17b3) — gated weight digest is redacted in public metadata; do not invent it.
- [Unsloth pinned tree](https://huggingface.co/api/models/unsloth/gemma-3-270m-it/tree/23cf460f6bb16954176b3ddcc8d4f250501458a9).
- [Neeze pinned model card](https://huggingface.co/Neeze/gemma-3-270m-it-vi-steer/blob/61df599c465049993125ae41a6a4ebef864851f3/README.md) and [file metadata](https://huggingface.co/api/models/Neeze/gemma-3-270m-it-vi-steer/tree/61df599c465049993125ae41a6a4ebef864851f3).
- [Pinned LFM GGUF tree](https://huggingface.co/api/models/LiquidAI/LFM2.5-350M-GGUF/tree/bb7ee58b243e4cede04187e323e760b04f8a0091).
- [Gemma terms](https://ai.google.dev/gemma/terms) and [LFM Open License](https://www.liquid.ai/lfm-license). Neither is Apache-2.0; don't claim unrestricted redistribution. A listing is not permission to accept terms on the owner's behalf, and future publication rights remain separate.

## Hand-off and blockers

- [Evaluation protocol](EVALUATION_PROTOCOL.md) and [reviewer roster](reviewer_roster.csv) are prepared. The roster contains 420 unique slots, including 300 EN-to-VI primary items, 60 direct-language controls, and 60 ordinary content items across 30 VI/EN pairs; **zero prompts and zero approved labels**. This is intentionally not a sealed holdout. Independent author/reviewer must provide fresh content privately and commit only the approved manifest/date/hash, not the questions/references.
- No new model run, prompt promotion, training, weight change or budget spending. Stage R26.2 remains HOLD until the independent review, authorized access, secure isolated runtime and cost preflight are documented. If exact matched mirror ancestry is unknown, treat findings as comparative rather than causal.
- Product K1/W1 remains separate: existing offline approved-original count remains zero. No document contents, app, Android, or release changed in this checkpoint.

## R26.1 — owner Gemma confirmation and cloud access blocker (23 Nov)

Owner reports accepting official Gemma terms. Actual Work shell has no configured Hugging Face token/cache credential or HF CLI; HTTPS HEAD to the pinned official config timed out. Remote browser displayed pinned repository as gated while signed out. The authorized secure sign-in form was submitted but Hugging Face returned CloudFront HTTP 403 (request blocked); no verified signed-in session or file download. No repeated attempts, credential capture, substitute mirror as a bypass, or paid cloud action. Owner confirmation recorded separately from verified access. Independent holdout review and secure runtime are still missing; R26.2 HOLD. Next dependency: an authorized, private artifact transfer or verified configured access and independent review. No model inference, training, publication, Android or AWS spend.
