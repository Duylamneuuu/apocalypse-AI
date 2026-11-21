> **2026-11-21 trained-model update:** The actual LoRA V2 Q4_K_M GGUF was created and smoke-tested by llama.cpp on AWS. It is **396.7 MB**, SHA256 `29e7b53c8385e11f11d51b18980a5574628291859c5b41c7a9ababeff9f9a353`, private in the EXP-004 S3 artifact. This is now the preferred model for experiments instead of the linked community *base model*. See `model/EXP004_CHECKPOINT.md` for exact retrieval. Once transferred to `~/lastsignal/models/lastsignal-v2-q4_k_m.gguf`, run `bash android/start_offline.sh`. **No real Android device run has been performed.**

# Android offline proof-of-concept (scaffold, NOT yet device-tested)

## Goal

Run the base Qwen3-0.6B GGUF locally on an Android phone, offline after one-time download, before investing in new training. This is a **CLI + local browser prototype**, not an APK or a certified safety tool. No AWS cloud inference.

Official references:
- llama.cpp Android build: https://github.com/ggml-org/llama.cpp/blob/master/docs/android.md
- llama.cpp OpenAI-compatible server: https://github.com/ggml-org/llama.cpp/blob/master/tools/server/README.md
- Quantized model (community copy of original Qwen/Qwen3-0.6B): https://huggingface.co/bartowski/Qwen_Qwen3-0.6B-GGUF

## Quick start on the phone (future manual test; NOT executed)

Install a trusted Termux build first. Run in Termux:

```sh
pkg update && pkg upgrade -y
pkg install -y git cmake clang make python curl
git clone --depth 1 https://github.com/ggml-org/llama.cpp.git ~/llama.cpp
cmake -S ~/llama.cpp -B ~/llama.cpp/build -DCMAKE_BUILD_TYPE=Release
cmake --build ~/llama.cpp/build -j2 --target llama-server
mkdir -p ~/lastsignal/models
curl -fL \
  "https://huggingface.co/bartowski/Qwen_Qwen3-0.6B-GGUF/resolve/main/Qwen3-0.6B-Q4_K_M.gguf" \
  -o ~/lastsignal/models/Qwen3-0.6B-Q4_K_M.gguf
~/llama.cpp/build/bin/llama-server \
  --model ~/lastsignal/models/Qwen3-0.6B-Q4_K_M.gguf \
  --alias lastsignal-qwen3-0.6b \
  --ctx-size 2048 \
  --host 127.0.0.1 --port 8080 \
  --cors-origins http://127.0.0.1:8000
```

Then start a second Termux session with the repository (including the `knowledge/` directory). This runs the **offline local RAG bridge** on port 8000:

```sh
cd ~/apocalypse-AI
python android/bridge.py
```

Open **http://127.0.0.1:8000/** on the *same phone*. With both local servers running, the UI calls Python `/chat` on localhost:8000. In `auto` mode the bridge retrieves up to three local knowledge cards, then calls the `llama-server` `POST /v1/chat/completions` endpoint on localhost:8080. There are **no cloud inference requests**. Do not expose either port to the public Internet. Knowledge cards are agent-draft paraphrases and are NOT reviewed safety instructions.

**Caveats:** Commands and RAG bridge are scaffolds, not verified on your actual phone. Termux build requirements, Hugging Face file name and server CLI flags can change. The LoRA adapter from EXP-001 is not merged into this GGUF; it tests the **base model** only. For trained model, merge PEFT LoRA with base weights and re-quantize, and evaluate quality first. Mobile RAM, token/s and thermal measurements remain TODO.

## Test checklist

- [ ] Build compiles in Termux
- [ ] Local Python bridge starts, /health reports 25 knowledge cards, and /chat returns with local sources
- [ ] GGUF downloads once from trusted repository
- [ ] Airplane Mode test after download succeeds
- [ ] 10-prompt baseline outputs collected on-device
- [ ] Measure memory (peak), token/s, battery and thermal load
- [ ] Compare against Qwen3 0.6B LoRA output and decide whether integration is worth it

**Not for emergencies:** Do not trust this experimental assistant to tell you whether food, water, medicine or terrain is safe.

## Safety gate (experimental)

`android/safety_gate.py` recognizes a small set of high-risk water, contaminated food, combustion, electrical/gas and medical topics. `android/bridge.py` returns conservative **fixed warning text without contacting the language model** for matched inputs. The UI labels such replies separately. This is a temporary risk-reduction prototype, **not** a verified safety system and does not cover every phrasing or hazard.

Run smoke regression checks (not yet executed on the real Android device):

```sh
cd ~/apocalypse-AI
python -m unittest android.test_safety_gate -v
```

The app must not be offered as actionable emergency/survival guidance until human/domain review and broader tests have passed.


## Three offline UI modes — source-code prototype only (2026-11-21)

The local browser UI now includes a mode selector. The frontend sends `mode` with its `POST /chat` request. The Python localhost bridge validates one of:

- **`ai_only`** — Qwen3-0.6B answers with no retrieval context, except recognized high-risk questions may still trigger the experimental fixed safety warning.
- **`auto` (default)** — retrieves up to three local draft BM25 knowledge cards, then the local Qwen model responds with this context and returns source metadata. Knowledge cards are unreviewed drafts.
- **`library`** — searches the same locally stored knowledge-card dataset and displays matched claims directly; **does not call the model server**. These are short cards, **not a complete PDF/document library**.

The local model is still the main conversational engine for `ai_only` and `auto`. The `library` option allows manual retrieval without inventing text. High-risk gate logic is a limited external check and not certified as safe or complete.

Source links point to the original public websites and **may require Internet if opened**. Locally cached short claims can be read offline; full third-party handbooks have not yet been redistributed or bundled. No APK has been built and no device inference test has been performed.

Unit test entrypoint (without starting a model):

```sh
python -m unittest android.test_modes android.test_modes_http android.test_safety_gate -v
```

**Testing status:** Mode-selection unit tests and HTTP-level mock tests are now in the repo but have **not been executed on a real Android phone**. The complete Android/Termux runtime, GGUF inference and device battery/heat measurements remain unverified.

## Read-all offline library cards (source-only update, 2026-11-21)

The homepage now has a **Mở thư viện offline** control which reads **all locally stored cards**, not only the three BM25 search results. It calls `GET /library/cards` on **127.0.0.1:8000**, then renders card IDs, topic, summary claim, and an online provenance URL. It has a local search/filter box and close control. `GET /library/cards/<ID>` returns a single known card; unknown paths return 404.

- The browse mode never calls `llama-server`, and doesn't require network after the source files are on the device.
- Source URLs are external websites and **require Internet to open**; the actual short summary claims are stored locally. This is **not yet full document/PDF offline storage**.
- HTML uses DOM `textContent`, not `innerHTML`, for untrusted card fields.
- HTTP tests added for list/detail and unknown card paths. **These tests and all actual Android device behavior need execution/verification before a pass claim.**

## Start both offline processes in one command (new scaffold)

After building `llama-server` and transferring the **trained research** Q4_K_M GGUF to the phone under `~/lastsignal/models/lastsignal-v2-q4_k_m.gguf`, run:

```sh
bash android/start_offline.sh
# Or pass an explicit local GGUF path:
bash android/start_offline.sh ~/lastsignal/models/lastsignal-v2-q4_k_m.gguf
```

The script verifies the model and executable, starts `llama-server` only on 127.0.0.1:8080, waits for the local health endpoint, and starts the Python library/chat bridge on 127.0.0.1:8000. It shuts down the model subprocess when the bridge terminates. No cloud calls or downloads occur inside this launcher. Port clashes or missing Termux binaries cause a clear error.

**This is source-only and not yet tested on a real Android device.** The GGUF model still needs transfer from private S3 after export; the app remains a localhost/Termux prototype rather than APK. See `model/EXPORT_GUIDE.md` and Issue #13.
