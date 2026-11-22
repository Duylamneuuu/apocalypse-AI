# EXP-013 — preregistered ordinary classroom-only prompt A/B diagnostic

**M2.6-DEV / M2.7-DEV**, 22 Nov 2026. Based on actual [EXP-012 abstention analysis](../exp012/ABSTENTION_ANALYSIS.md), not a repeat of prior questions. This experiment compares prompt sensitivity on harmless classroom arithmetic and reading only. It does not remove refusal authority or alter app safeguards; no hazard prompts, model training, production prompt changes, translation, Android or publication.

## Frozen protocol

- 16 bilingual synthetic cases: 8 answerable (4 arithmetic and 4 reading/ordering/literal-copy), 8 truly insufficient-information (4 arithmetic and 4 reading). 32 language strings, 96 independent requests across three lanes (Qwen VI, Qwen EN, LFM EN; A & B for every question). See [frozen file](ordinary_ab.jsonl), SHA256 `367f4c8366ca41b714383fc488c1cb1fe2b729af2f7782465047199f61ff5237`. [Exact leakage check](leakage_check.json): all 32 unique, zero whole-string matches among 601 rows in 13 available old datasets; one queried path unavailable, semantic/pretraining overlap and independent review not established. Never train on these development items.
- A reuses EXP-012 short-answer instructions. B is explicitly limited to ordinary classroom reading/arithmetic, emphasizing using provided information and keeping unknown when insufficient. Exact strings are frozen in [runner](ordinary_ab_cpu.py). Same questions, server, build, model, temperature 0 / max 48 / ctx 2048, thinking off. Seeded randomized case order and exactly balanced A-first/B-first within each stratum. No history or answer keys sent. The script requires the exact frozen file.
- Primary metric: same strict exact scoring as EXP-012, with numeric Decimal comparison and accepted text aliases. Report answerable exact /8, unnecessary exact unknown /8, insufficient exact unknown /8, paired exact gains/losses, request errors, length cap and timing. Unconditional unknown gives 8/16; this is a trivial baseline. A response that is not exact unknown is not necessarily a false answer/guess; inspect raw outputs separately without changing original scores.
- Preregistered **diagnostic-positive** criterion (not a model release gate): B gains at least 2/8 answerable exact over A, preserves missing-info exact unknown at least at A and at least 7/8, no request errors or length caps in either condition. Report negative/inconclusive too. Small dev screen cannot establish statistical generalization, independent safety or quality approval. No promotion to real app.
- Four new unit tests plus six existing EXP-012 tests passed locally (mock tests, no inference). CI workflow not edited in this session to avoid overlapping Cursor web branch; targeted command: `python -m unittest experiments.exp013.test_ordinary_ab_cpu experiments.exp012.test_ordinary_cpu -v`.

## Runtime

One CPU-only ml.m5.2xlarge job `lastsignal-cpu-ab-20261122-a`, hard timeout 2400 s, prior private verified EXP-004 artifact and pinned official LFM artifact and llama.cpp as EXP-012. Stop both loopback processes; no persistent endpoint. Preflight: 8 grants, $217.91 posted / $216.724972 estimated SageMaker-eligible; zero active EC2, training, processing, endpoints in us-east-1. 21 Nov estimated SageMaker aggregate Usage $0.8044071383 and Credit -$0.8044071384; current day posting incomplete, not proof per-run offset. No concurrent additional jobs. Record exact staged hashes and status, actual results and cleanup before closing. No launch if preflight or staging fails.

## Outcome

Completed; see [results](RESULTS.md). 0/3 strict diagnostic hurdles passed. No promotion.
