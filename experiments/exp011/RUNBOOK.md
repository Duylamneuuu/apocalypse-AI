# EXP-011 — translation-only recovery 

Correct one measured compatibility problem, substitute an independent official accessible translator for the blocked Argos. No LLM inference or training. One bounded CPU batch.

- Same 16 frozen bilingual ordinary statements, both directions, sha256 `ce287c99f5a856f155509ca6f1e2250a4c83ab93744d33d5393ab6435e84b505`. Preserve EXP-010 preregistered meaning review rule. No emergency/operational instruction translation. No translation integrated into app.
- EnViT5 official original pinned revision, previous observed source hash, CT2 4.8.3 and Transformers 4.57.3. [Transformers dtype documentation](https://huggingface.co/docs/transformers/v4.57.3/en/main_classes/model); CT2 [conversion docs](https://opennmt.net/CTranslate2/guides/transformers). Convert INT8, test CPU beam 1, record actual size/latency.
- [OPUS-MT en-vi](https://huggingface.co/Helsinki-NLP/opus-mt-en-vi/commit/989c9fb9ec63987901022baf0182dcec3e149be6), [vi-en](https://huggingface.co/Helsinki-NLP/opus-mt-vi-en/commit/c8d2853e77f5fae31124d993e0b35176b1c8914e). Apache-2.0; same conversion, beam 4. This tests candidate configurations rather than same decoding. Exact weights/tokenizer bytes and hashes recorded. No Argos retries or bypass.
- One ml.m5.2xlarge, no GPU, 1800s cap, no persistent endpoint. Job `lastsignal-cpu-translation-20261121-b`. Only source code + fixed synthetic ordinary translation data as input, no private model archive needed. All conversion intermediate artifacts temporary; private evidence only.
- Gate at least 15/16 PASS and zero material meaning changes, FAIL, ERROR per direction. Manual single-agent review provisional, independent broader evaluation needed before any product use. No safety claims. If neither passes, report negative result and hold integration.

## Terminal status

EXP-011 completed, 139 CPU billed seconds, 64 valid translations: EnViT5 12/16 VI→EN + 15/16 EN→VI PASS, OPUS 5/16 + 6/16; both failed zero-material-change gate. Actual EnViT5/LFM 511.4 MB vs Qwen 396.7 MB; OPUS/LFM 384.1 MB but serious meaning errors. No translator promotion. Zero active compute, $217.39 estimated / $217.91 posted; individual offset pending. [Measured report and review](RESULTS.md). No further automatic retries.
