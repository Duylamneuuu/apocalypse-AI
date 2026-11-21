# Optional offline translation — feasibility notes

Owner preference 2026-11-21: Vietnamese is helpful for the Vietnamese-led project, not a mandatory output language. An English-first model is acceptable. Do not infer model competence from fluent translations.

| Candidate | Official/available artifact evidence | Packaging and limits |
| --- | --- | --- |
| Google ML Kit on-device Translation | [Android integration](https://developers.google.com/ml-kit/language/translation/android), [supported languages](https://developers.google.com/ml-kit/language/translation/translation-language-support), [overview](https://developers.google.com/ml-kit/language/translation) | Approximately 30 MB per downloaded language model, supports Vietnamese and English; Android SDK integration, initial download needed. Not an open-weight standalone translation model; Google's [usage/attribution terms](https://developers.google.com/ml-kit/language/translation/translation-terms) apply. Actual bytes, device latency and quality still unmeasured. |
| Argos / LibreTranslate translation packs | [Published pack list](https://github.com/LibreTranslate/Documentation/blob/main/src/content/docs/guides/supported_languages.md) | 65 MB en→vi and 63 MB vi→en downloads (128 MB aggregate); actual unpacked size/runtime/license of each pack must be separately assessed. Android portability not verified. |
| Helsinki OPUS-MT Marian | [en→vi](https://huggingface.co/Helsinki-NLP/opus-mt-en-vi), [vi→en](https://huggingface.co/Helsinki-NLP/opus-mt-vi-en) | Apache-2.0 model cards; standalone translators could be quantized, but disk/latency/runtime and actual accuracy unmeasured. Two directional models. |

Google explicitly describes on-device translation as appropriate for basic/casual translation, not a high-fidelity guarantee. Test actual ordinary-language meaning preservation, numbers/units, negation and missing-information statements, display original language/optional translation and distinguish the two. For any emergency-related content, do not treat machine translation or raw model output as verified guidance. No translation pack downloaded or installed here. No Android work before existing web/library gates.

Decision depends on EXP-009 English ordinary reasoning results; if LFM is unsuitable even in English, a translator does not solve that issue. Keep Qwen V2 as main until evidence supports a change. Compare full installed footprint and device latency, not just GGUF weights.
