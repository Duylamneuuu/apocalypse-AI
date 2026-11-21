# Offline source-linked knowledge pack (prototype)

`knowledge/v1/facts.jsonl`: 25 short Vietnamese claim cards with source URLs. These were paraphrased from source pages by an agent and are marked `agent_paraphrase_needs_review`. **They are not independently audited survival advice**.

`knowledge/retriever.py`: pure Python, stdlib-only BM25-style search; uses Vietnamese accent normalization for lightweight text retrieval. It does not read the Internet and requires no embedding model or vector database.

Example from the repository root:

```sh
python knowledge/retriever.py "Nước lũ nhìn trong có uống được không?"
python knowledge/retriever.py "Bếp than trong phòng kín" --limit 2
```

Outputs contain source URLs, risk-relevant context and a relevance score. A score is **text-match relevance, not factual certainty**.

Recommended integration:

1. Retrieve the top 2–3 cards (or none if retrieval has no useful hits).
2. Provide cards as external references and tell the LM to state uncertainty whenever these are insufficient.
3. Preserve source URL and do not assert the model independently validated a claim.
4. Never let a low-scoring/irrelevant card override explicit risk or verified safety knowledge.
5. Before user-facing distribution of a knowledge pack, validate facts, dates and content licenses with authoritative sources.

The current mobile demo `android/web/index.html` now routes through `android/bridge.py` to retrieve up to three BM25 cards and query a local llama-server. **The bridge is a source-code prototype only; no Android device test has been run.**
