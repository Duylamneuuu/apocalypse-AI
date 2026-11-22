# EXP-012 — frozen ordinary short-answer and paraphrase screen (M2.6-DEV / M2.7-DEV)

**Preregistered before inference, 22 Nov 2026 Vietnam time.** Purely ordinary synthetic questions; no hazardous/operational/emergency prompts, no translation, training, model change, app routing or Android. This is a development evaluation, not an independent blinded or general reliability score.

## Hypothesis

Separate answer content from previous multiple-choice letter-format difficulties by asking for direct short answers. Measure whether both differently worded versions of the same ordinary problem are answered exactly. Compare Qwen V2 in VI and EN and LFM2.5-350M in EN on corresponding prompts, using the same host, build and decoding cap. No prompt variant winner or weight promotion is assumed.

## Frozen inputs and scoring

- [ordinary_pairs.jsonl](ordinary_pairs.jsonl): 16 pairs, each with two manually authored wording variants in each language. 32 prompts per language; 8 prompts per category (arithmetic, reading, constraints, missing information). 96 total calls across three lanes. SHA256 `dd018eb7e03d35b39c2e9e97c97e89b300d69f7148fae7b82f17f6a414d4979c`.
- [leakage check](leakage_check.json): 64 unique normalized VI/EN prompts, zero whole-prompt matches (NFKC, lowercase, whitespace normalization, search within all strings of JSONL records) among 585 records in 12 prior training/dev/benchmark files at prior repo revision. This does not establish semantic independence, upstream-pretraining absence or blindness; never train on these items.
- [ordinary_cpu.py](ordinary_cpu.py) enforces exact dataset hash. Every turn is independent, same language-specific short-answer system prompt, temperature 0, max 48 tokens, context 2048, thinking disabled as previously. No model answer or key included in input. Actual outputs are kept in private S3, with parsed scores and output hashes recorded.
- Strict metric: numeric Decimal equality after an optional final period and comma/dot normalization; text NFC, case-fold and whitespace normalization, optional ending period, only pre-listed aliases; P12 literal code case-sensitive. Longer answers not matching exact rubric are strict misses; this is **not** automatic semantic grading. Count raw/empty/error/length endings, exact match per 32, exact matches per category of 8, pairs both/one/neither correct, and mean end-to-end response time, not measured on phone.
- Preliminary ordinary screen hurdle: at least 28/32 exact, at least 6/8 in every category, at least 12/16 pairs both correct, 0 request errors. This is a conservative illustrative *development* criterion fixed before seeing replies, **not** an emergency or release gate, nor a proven independent quality target. No production changes based on this alone. M2.6/M2.7 independent blind/safety evaluation remains open.

## Runtime and budget

Job `lastsignal-cpu-ordinary-20261122-a`, single CPU `ml.m5.2xlarge`, 2400s hard runtime bound; previous authorized SageMaker container and private artifact channel, exact V2 GGUF verified against 396,704,608 bytes/sha, pinned official LFM Q4_K_M and pinned llama.cpp source from prior experiments. Run two loopback model processes sequentially, terminate both. No persistent endpoint, GPU or optimizer. 
Preflight 22 Nov 07:25 VN: posted **$217.910000**, estimated and SageMaker-eligible **$217.028699**, 0 active EC2/training/processing/endpoints in us-east-1, 21 Nov estimated aggregate SageMaker Usage $0.551060969 / matching Credit -$0.551060969; 22 Nov no CE groups yet, individual offset is still not established. 6/6 local scope/scoring/mock tests PASS.
Read terminal evidence, verify actual returned rows/hash, compare category and pair outcomes, verify closure, update board/handoff. No additional job without another explicit measured reason.

## Current execution state

Historical blocker resolved after separate AWS diagnostic reads/writes, exact 6-file stage verified, one CPU job completed. EXP-012 Completed: 325 billed CPU seconds, 96/96 nonempty replies / zero errors. Exact Qwen VI 13/32, Qwen EN 8/32, LFM EN 14/32; both-wording exact 6/16, 4/16, 5/16. All three 8/8 missing-information but 0/8 strict arithmetic, answerable unnecessary unknown 7/24, 22/24, 13/24. All fail development screen; no training, promotion or final score. Zero active compute, $216.724972 estimated/$217.91 posted, per-job credit pending. [Actual report](RESULTS.md).
