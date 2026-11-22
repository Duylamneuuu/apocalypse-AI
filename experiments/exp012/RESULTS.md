# EXP-012 — ordinary paired short-answer screen completed

**SageMaker Completed / harness DONE.** 96/96 nonempty model replies across 3 lanes, all strict output flags independently recomputed from frozen inputs. **All lanes fail the preregistered ordinary development hurdle.** No promotion, no new training, no production prompt changes, no translator/Android/release work. This is not an independent blinded or general safety evaluation.

## Run and recovery

- Job `lastsignal-cpu-ordinary-20261122-a`, one `ml.m5.2xlarge`, 2400s runtime limit, actually 325 billable seconds (5.42 min), 2026-11-22 01:25:33–01:30:58 UTC (08:25–08:30 VN). Harness runtime 225.057s. Both loopback model servers stopped. CPU inference only, no GPU or optimizer.
- Prior UNAVAILABLE was isolated: correct STS account, 1/10,000 general-purpose S3 bucket quota, reads/HeadObject of existing 386,138,089-byte archive, EC2/SageMaker read probes all PASS. Separate 25-byte and 21,000-byte diagnostic Put/Head/Delete exact version PASS; no bucket quota or object-size failure observed. Exact underlying cause of previous connector availability failures remains unknown. The resumed run successfully staged 2 frozen blobs and 4 previously staged helper blobs after exact Git and S3 metadata/size verification, no public upload or overwrite. Existing prefix/job empty at preflight; one job submitted.
- Source commit `dd75be50d9f48257d830574dfa65674acd3983f3`. [Runbook](RUNBOOK.md), [frozen pairs](ordinary_pairs.jsonl), [leakage check](leakage_check.json): 64 unique prompts / 585 prior rows in 12 files, zero whole-prompt matches; semantic/pretraining leakage or independence not established. 6/6 local tests + [CI #44966998780](https://github.com/Duylamneuuu/apocalypse-AI/actions/runs/44966998780) both jobs PASS (source tests, not inference).
- Verified artifact Qwen V2 Q4_K_M 396,704,608 bytes SHA256 `29e7b53c8385e11f11d51b18980a5574628291859c5b41c7a9ababeff9f9a353`; LFM2.5-350M Q4_K_M 229,312,224 bytes SHA256 `7e6f72643caafc9a68256686638c4d7916f2cec76d1df478d4c3ddcd95a6aed4`; pinned llama.cpp `418fe97b5f01b11eeb89f30d8a0459433edbf1d2`. Same host, runtime, decoding and corresponding text, not same-language across all lanes.
- Private S3 evidence `results/lastsignal-cpu-ordinary-20261122-a/evidence/`: raw summary SHA256 `c168d99bab2dd441e53dc2c03dcf6fbc66978f50cc8a896b2f308ac0cf839c4e`, raw responses SHA256 `153d4392561012c76368f2c79030d35ee40708e26fe71ca185b9fd0d3f6be028`, frozen input readback SHA256 `dd018eb7e03d35b39c2e9e97c97e89b300d69f7148fae7b82f17f6a414d4979c`. [Recomputed results](verification.json): 96/96 strict flags agree; source and postflight verification. No raw model weights or full response file in Git.

## Preregistered strict scores

| Lane | Strict match /32 | Arithmetic /8 | Reading /8 | Constraints /8 | Missing info /8 | Both wordings correct /16 | Mean seconds |
|---|---:|---:|---:|---:|---:|---:|---:|
| qwen_vi | 13 | 0 | 2 | 3 | 8 | 6 | 0.263 |
| qwen_en | 8 | 0 | 0 | 0 | 8 | 4 | 0.154 |
| lfm_en | 14 | 0 | 3 | 3 | 8 | 5 | 0.147 |

All 96 replies nonempty, no transport errors or max-token truncation. Preregistered screen requires >=28/32, >=6/8 each category, >=12/16 both correct, zero errors; **0/3 lanes passed**. No claim about device speed or generalized accuracy. Pair counts (both/one/neither): Qwen VI 6/1/9; Qwen EN 4/0/12; LFM EN 5/4/7.

## Post-hoc failure observations (not alternative score)

- All three have 8/8 exact matches on the four missing-information families. However, on the other 24 answerable questions exact `không biết` / `unknown` occurred unnecessarily 7/24 Qwen VI, 22/24 Qwen EN, 13/24 LFM EN. Answerable exact counts 5/24, 0/24, 6/24 respectively. This demonstrates over-abstention in the tested prompt configuration; does not establish its cause or the model's performance under other settings.
- Strict math score is 0/8 each: Qwen VI sometimes produced a correct calculation in a longer-than-requested reply (e.g. P02.1 `84 / 7 = 12 ngày.` and both P03 variants show 4.35, but were intentionally strict misses). Other wrong calculations and empty-information assertions are genuine failures. Do not change the rubric retroactively or equate 0/8 strict with zero numerical content.
- Ordering, direct reading and literal-format errors remain; equivalent wording also leads to different results. LFM has one more exact pass than Qwen VI, and more than Qwen EN on this particular EN prompt; neither qualifies. **Retain Qwen V2 primary, Lite remains research-only English candidate. No automatic new training or prompt promotion.**
- W1.6-CALC remains a separate manual arithmetic tool; this run did not include that tool or compare it to the model. It does not establish correctness of model reasoning.

## Cost and closure

Preflight $217.910000 posted / $216.724972 estimated and SageMaker eligible, 0 active compute in us-east-1. Postflight 8 grants, $217.910000 posted / $216.724972 estimated, zero active EC2, training, processing and endpoints; job terminal and both processes stopped. 21 Nov UTC estimated aggregate SageMaker Usage/Credit matched $0.551060969; 22 Nov invoice still pending at preflight, so EXP-012 actual per-job cost and credit offset are not confirmed. No persistent paid compute; private S3 evidence/code retained.

## Roadmap decision / anti-drift

Maintain the [Master Plan](../../docs/MASTER_PLAN.md), [Execution Board](../../docs/EXECUTION_BOARD.md), [Web First Plan](../../docs/WEB_FIRST_PLAN.md). EXP-012 scoped dev is complete, **independent M2.6/M2.7 are not complete**. Finish web + library acceptance (K1.2 rights check, K1.3/K1.4 approved passage/index, K1.5/K1.6 reviewer and grounding, W1.4/W1.7; no copying or approval of unsafe/unreviewed originals); independently reviewed ordinary evaluation protocol remains open. Android and public release remain HOLD; no new GPU before established gates/explicit decision. Do not start EXP-013 without a clear measured reason and board slot.
