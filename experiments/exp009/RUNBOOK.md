# EXP-009 / M2.4-LITE — English follow-up (owner language preference clarification)

**Hypothesis:** separate the poor Vietnamese-language result of EXP-008 from ordinary reasoning in a supported language. English is acceptable to owner; Vietnamese remains an optional product preference. This trial uses the same 18 ordinary scenarios, manually translated into English, same IDs/categories, frozen SHA256 `3f228699ebffd27d7d66b59843189a7a49aa9001f601d3fcbde47ebca10a4b42`; no hazard/medical generation. Not a new independent holdout or a machine translation evaluation.

- Exact pinned LFM and private V2 GGUF, same verified CPU harness as EXP-008, same raw prompt except output language English, same temperature/context/max token budget, native templates. One ml.m5.2xlarge, 2400s max, no training/GPU/endpoint. Job `lastsignal-cpu-lite350-en-20261121-a`. Two sequential lanes.
- Test scope: 18/18 aligned and immutable, local wrapper tests PASS. Compare same-language LFM vs V2, separately contrast LFM VI vs EN descriptively. Review accuracy and fluency; record length and latency, no unsupported mobile claim. Actual translation quality, extra model size and latency not assessed. If promising, future separate offline translation feasibility investigation, otherwise retain Qwen.
- No raw non-ordinary outputs, public model, no safety certification, no Android. Preflight verify budget and zero active compute. Private S3 evidence only. 

**Terminal:** [actual result](RESULTS.md), Completed 350 billable seconds, 18/18 each. English LFM 10 PASS/5 PARTIAL/3 FAIL vs V2 12/2/4. LFM is an alternative Lite candidate only; optional translation remains untested. Both servers stopped; zero active compute.
