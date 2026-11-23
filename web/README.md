# LastSignal desktop/browser web app — W1

**Status:** real V2 GGUF + web bridge + Chromium technically verified in a separate AWS CPU runtime; source/answer quality remains research-only. Physical desktop and Android not tested. Android work is deferred until web + credible offline library are ready. Full plan: [docs/WEB_FIRST_PLAN.md](../docs/WEB_FIRST_PLAN.md).

## What already exists

The browser UI is the existing `android/web/index.html`, served by the existing Python `android.bridge` on `http://127.0.0.1:8000`. The name `android` is historical. On a desktop it is still a web app. It supports AI-only, Auto AI + **reviewed original offline passages** (if any are approved), and library-only modes. The existing 25 cards are draft AI paraphrases, shown in a **separate draft tab**, NEVER treated as reviewed original source passages in Auto mode. The source-reviewed offline corpus is currently **empty**, so Auto has no trusted document citations.

`web/launch.py` is the desktop-specific startup wrapper, **not another copy of the bridge**. It starts `llama-server` locally with the real fine-tuned GGUF and waits for its health endpoint, then launches `android.bridge`. No permanent AWS endpoint, account or remote inference. Both ports bind only to 127.0.0.1.

## Requirements

- Python 3.10+ (stdlib only for launcher/bridge).
- A locally built official `llama.cpp` **llama-server** binary suitable for your computer (may be `llama-server.exe` on Windows); it is NOT automatically downloaded by this script.
- The actual **EXP-004 Qwen3-0.6B LoRA V2 GGUF**, transferred legally/privately from `s3://lastsignal-ml-791316000494-us-east-1/results/lastsignal-gguf-export-20261121-a/output/model.tar.gz`. Extract `lastsignal-v2-q4_k_m.gguf`.
- GGUF SHA256 **`29e7b53c8385e11f11d51b18980a5574628291859c5b41c7a9ababeff9f9a353`**; expected size 396,704,608 bytes.
- Enough free memory/CPU for Qwen3-0.6B inference. Performance is **not yet measured on desktop**.

## Run

On Windows (PowerShell) from the repo root, adjust paths:

```powershell
python web/launch.py --model "C:\Models\lastsignal-v2-q4_k_m.gguf" --llama-server "C:\llama.cpp\build\bin\Release\llama-server.exe"
```

On Linux/macOS:

```sh
python3 web/launch.py --model "$HOME/models/lastsignal-v2-q4_k_m.gguf" --llama-server "$HOME/llama.cpp/build/bin/llama-server"
```

Then open **http://127.0.0.1:8000/** in the browser **on the same computer**. Startup verifies the GGUF checksum, checks that local ports 8000 and 8080 are free, launches both local services and stops both on Ctrl+C. Local logs are written under `~/.lastsignal/logs`. Do not commit logs if they contain private conversations.

For a later model version, explicitly override `--expected-sha256` with the new independently verified hash. This must never be an excuse to skip artifact integrity checks.

## Acceptance status

- [x] Source-only launcher written, hashes and loopback specified; no model binary or cloud credentials included.
- [x] **7/7 local Python 3.13 tests passed**: six unit tests plus a POSIX stub-integration process test exercising startup, localhost health and subprocess cleanup. See `web/test_launch.py` and `web/test_launch_process.py`. **Fake servers/models only**, not real model inference.
- [ ] Real GGUF transferred and independently verified outside the SageMaker job.
- [ ] Real llama-server boot and browser response verified on desktop.
- [ ] More usable responsive UI, history/clear/retry, source displays and full offline **original** document browsing.
- [ ] 10+ real Vietnamese prompts with timings and error logs, no outside inference.
- [ ] Web integration regression tests and source corpus coverage sign-off.

**Never describe the current 25 draft cards as the complete survival library.** The full source pack requires source permissions, original retained passages, stable citations, independent risk/source review and coverage across the 12 domains in the web-first plan.

## Security/quality limitations

This is a localhost research demo; do not bind it to 0.0.0.0, place it on an unauthenticated public server or mistake the current experimental high-risk keyword gate for medical/emergency certification. The AI can be wrong; do not use it for actual emergency decisions.

A public Vercel deployment **does not** magically make a local GGUF available to arbitrary visitors. Public demo inference would be a separate, explicitly costed and secured architecture decision.

### W1.1 test evidence — 2026-11-21

Run on the isolated Linux test environment (Python 3.13):

```bash
python -m unittest web.test_launch web.test_launch_process -v
# Ran 7 tests in 2.373s — OK
```

The process-integration test starts a **fake** localhost model service on port 18080 and a fake Python bridge on 18000, verifies both HTTP health checks, sends SIGINT to the launcher, and verifies both ports become reusable. Tests **do not** use the real EXP-004 GGUF, original Python bridge, Android, AWS or outside networking. The test revealed and fixed a restart regression: `is_port_free` now uses `SO_REUSEADDR` to avoid reporting recently closed HTTP sockets in `TIME_WAIT` as active listeners. On Windows this POSIX-only integration case is skipped; the six pure-Python tests remain applicable.

## W1.3 desktop UX/source-only patch — 2026-11-21

- Existing `android/web/index.html` (shared browser UI) now uses a centered desktop-friendly chat layout, with localhost model readiness display, a **clear current session** action, **JSON export to a local file**, and Ctrl+Enter keyboard submit. No external LLM calls or server-side conversation storage were introduced.
- The bridge has a new `GET /model/status` endpoint. It consults **only** `http://127.0.0.1:8080/health` with a 2-second timeout; returns `model_ready: false` if no local model responds. It does not trigger inference or AWS usage.
- **Mock smoke executed** against the exact revised inline JavaScript in an isolated JavaScript VM: script syntax parsed; simulated model-status, chat reply, JSON export and clear all passed; observed only relative local API paths. This is NOT a full Chromium/desktop integration or actual GGUF test.
- Two Python HTTP regression cases for ready/unavailable local model status were **added** to `android/test_modes_http.py`. They still need real CPython test execution before a PASS claim. Node smoke runner: `node web/test_client_dom.mjs` (new file, to be rerun on a local checkout).
- Privacy: JSON export is a **user-initiated file download**. No automatic persistent conversation history yet; W1.5 remains open.

### GitHub Actions regression — PASS on 2026-11-21

[Run #44885954004](https://github.com/Duylamneuuu/apocalypse-AI/actions/runs/44885954004) completed successfully on Ubuntu runner (Python 3.11, Node 22): **20/20 Python unit/HTTP tests passed** across existing localhost launch, bridge and source-registry validators; plus `node web/test_client_dom.mjs` passed for client readiness, simulated chat, JSON export and clear history.

Two earlier failed CI attempts detected (and fixed) a pre-existing malformed mock llama response (missing final `}`), and a Node VM microtask race in the new UI test. These are now regression-tested. **No real GGUF inference, full graphical browser or licensed offline document pack was exercised by this workflow.** GitHub Actions consumes standard hosted-runner minutes, not AWS GPU credit.

## Offline original-source library foundation (K1.3/K1.4)

- [Source contract and status](../knowledge/approved/README.md). Original passages are strictly opt-in after per-document human rights/factual review and exact SHA256; no unlicensed documents were bundled.
- New source-only/local endpoints: `GET /library/documents`, `GET /library/documents/<ID>`, `GET /library/search?q=...`. No LLM call required for these.
- The library UI first opens original approved documents; users may explicitly open the separate **25 unreviewed AI summary cards**. An empty original-documents pane is correct because **0 approved documents/0 approved passages** currently exist.
- Auto AI mode uses only approved local passage text for model context and returns verified-provenance metadata only when the corpus actually contains appropriate records. It does not treat the legacy AI-summary cards as reviewed references.
- [CI #44887071958](https://github.com/Duylamneuuu/apocalypse-AI/actions/runs/44887071958): **35 Python tests PASS** (rights/checksum/index/HTTP/launch/source catalog) and Node mock DOM smoke PASS. These are **synthetic data/mocks**, NOT real verified source content, physical browser screenshots, or actual GGUF inference.

## Actual Chromium browser integration regression (W1.6; 2026-11-21)

- [GitHub Actions run #44889181735](https://github.com/Duylamneuuu/apocalypse-AI/actions/runs/44889181735) **SUCCESS**, including existing Python unit/HTTP tests and Node stub tests plus a **real headless Chromium run** of the actual localhost Python bridge. [Mock-only screenshot artifact](https://github.com/Duylamneuuu/apocalypse-AI/actions/runs/44889181735/artifacts/14701477092) was created; this is a browser UI screenshot, not a real AI or approved reference source screenshot.
- The test uses pinned Playwright 1.56.1 and Ubuntu 24.04 (not `ubuntu-latest` whose Ubuntu 26.04 currently breaks that Playwright version); it runs with **fake HTTP model** and **ephemeral synthetic reviewed-document fixture**. It did **not** download EXP-004 weights or infer from the actual GGUF.
- Seven browser scenarios passed: (1) chat over real local HTTP, (2) export/delete session, (3) empty approved corpus + 25 separate draft cards, (4) draft browse with model unavailable, (5) synthetic approved document read and accent-insensitive search, (6) auto model call with correct synthetic passage citation, (7) no browser requests outside 127.0.0.1:8000.
- A real defect was caught and fixed: `/library/documents/<id>` did not decode percent-encoded stable IDs (e.g., `TEST%3ADOC-1`); Python HTTP regression test now protects it.
- To run locally in a clone (requires Node 22, Python 3.11 and Playwright Chromium download):

```sh
npm install --no-save --ignore-scripts --no-package-lock playwright@1.56.1
npx playwright install chromium
node web/test_browser_e2e.mjs
```

- You can point the local bridge to your **separately rights-cleared document pack**, stored outside the source repo, with `LASTSIGNAL_APPROVED_CORPUS_DIR=/path/to/approved-corpus`. The same metadata and checksum gates still apply; this never downloads or grants licensing.
- Remaining WEB product acceptance: **actual GGUF V2 private transfer/hash, real model inference, real reviewed offline documents and performance measurement**; W1.2/W1.7 remain open. Android remains HOLD.

## Work handoff for real model transfer — M1.3/M1.4/W1.2

Use the [Work-specific private GGUF transfer, hash verification and real localhost inference runbook](../docs/WORK_M1_W1_HANDOFF.md). It includes step-by-step commands and explicitly prohibits sharing S3 access credentials/presigned URLs publicly.

Code added 2026-11-21: [safe EXP-004 verifier](verify_exp004_archive.py), [synthetic-only unit tests](test_verify_exp004_archive.py), [10-question real web smoke recorder](real_model_smoke.py). [CI #44892614980](https://github.com/Duylamneuuu/apocalypse-AI/actions/runs/44892614980): 47 Python tests and actual Chromium-with-stub E2E PASS. **The private GGUF is still not downloaded or independently executed in this session**; those require authorized Work/local runtime access.

### Portable desktop fallback (M1.3–W1.2)

Use `python -m web.run_desktop --archive <private-model.tar.gz> --llama-server <trusted-official-binary>` from repo root, or replace the archive argument with `--download-s3` only on a machine with an already-authorized AWS CLI. The runner checks the exact archive length, independently verifies the GGUF/report, starts the existing local app, runs the actual ten-question smoke and opens localhost in a browser. Keep it running for manual UI checks, then Ctrl+C. Private per-run files stay outside the repository; the model/outputs are not committed. See [Work handoff](../docs/WORK_M1_W1_HANDOFF.md). **5 preparation-only unit tests pass; real Windows/Work inference remains untested.**

## Actual real-model cloud CPU acceptance (W1.2, 2026-11-21)

[EXP-005 final](../experiments/exp005/RESULTS.md): exact EXP-004 GGUF independently verified, 10/10 HTTP (6 direct +4 fixed guard, direct mean 1.125s), 9/9 actual Chromium scenarios, verified private screenshot. C uses non-thinking prompt, separate source-less AI/Auto wording, guard provenance labels. Simple arithmetic/follow-up worked but unit conversions and GPS were wrong. This is not real-device testing or safety certification. 0 actual approved original passages; no public endpoint is running.


## W1.5 — optional local chat history (2026-11-21)

- Conversation persistence is off by default. **Lưu chat trên trình duyệt này** explicitly opts in to plaintext browser-origin localStorage; no cloud sync or encryption. Do not enable on a shared browser profile. Turning it off deletes the stored chat, leaving the current live session; **Xóa đoạn chat** deletes both and resets opt-in. Deletion/write failures show a notice; if storage cannot be cleared, use the browser's site-data settings. Downloaded JSON exports are independent files and must be deleted separately.
- Up to the latest 50 completed chat turns (100 messages) are eligible for save/export, with a bounded serialized size. Failed and library-only requests are not persisted. Reload restores only plain text and the selected mode, not old citation links, retrieval or guard provenance. A visible warning distinguishes old text from a verified answer. Cross-tab writes/deletes turn off saving in other active tabs to avoid stale silent restoration.
- Context sent to the loopback bridge is bounded separately to at most five complete recent turns + current question and 11.5KB UTF-8 request size, addressing the previous long-chat request limit. Save/restore runs locally; no model change or new request during restore. 
- Local Node DOM regression PASS for default-off, opt-in, write failure, failed turn, long/Unicode context, cross-tab change, and clear. Actual Chromium with stub model and local-web checks both PASS in [CI 44911703979](https://github.com/Duylamneuuu/apocalypse-AI/actions/runs/44911703979) (code commit `0c1c105c04c36d3db3dfd47e744c0bc9a001b9ed`), including default-off reload, restored context, markup rendered as text, cross-tab erase, corrupt storage recovery. Previous real GGUF technical browser evidence is EXP-005, not a real inference re-test of this feature.

## W1.3 — interface language and local chrome (22 Nov 2026)

The same `android/web/index.html` now has a Vietnamese/English control for buttons, labels, status, and warnings. The choice is stored in this browser under `lastsignal.ui-lang.v1` and defaults to Vietnamese. It does not translate model replies, source passages, card claims, titles, or publisher text. Ctrl or Cmd+Enter sends the current question. Escape cancels a request that is still waiting, or closes the library when no request is in flight. A pending bubble and a disabled send button show while the local request is running. If the loopback bridge or model is down, the page shows a banner and an error bubble and still opens the offline library. The header counts turns in the current session. On screens narrower than 720px the page scrolls as one column. The calculator page uses the same language key for its labels; the calculation itself is unchanged and still reports Vietnamese error text that the page can display in English.

Local evidence on 2026-11-22, fake model and ordinary synthetic data only: 108 Python tests OK, 8/8 calculator tests, DOM smoke PASS, and Chromium E2E PASS, including a language switch that left the stub reply unchanged. Viewports 1280, 768, and 390 had no horizontal overflow. This does not rerun the real EXP-004 GGUF. Earlier real-model browser evidence remains EXP-005.

## W1.6-CALC — ordinary offline arithmetic (22 Nov 2026)

The local browser header now includes **Máy tính offline**. It opens a separate tab and calculates explicit numeric expressions in the client with exact rational arithmetic, including decimal comma, fractions, and grouping. No chat/model call, auto-routing or network request after local assets load; no units or text instructions; not a guarantee of correct AI reasoning. [Implementation/limitations and verification](CALCULATOR.md): 8/8 Node tests + 88/88 Python regression tests PASS, DOM smoke PASS, local Chromium unavailable due to environment permission; [actual Chromium CI](https://github.com/Duylamneuuu/apocalypse-AI/actions/runs/44952799894) PASS. No AWS compute used.

## K1.2 rights-review catalog extension (22 Nov 2026)

The link-only catalog now has 22 entries across 12 topics (17 direct-open, 5 previously blocked). Three NEMA New Zealand links include a publisher Vietnamese planning PDF and two English HTML pages. Browser shows a jurisdiction warning, exact country publisher name and pending rights/content status. No PDF text, no approved passages, no automatic retrieval into chat. [Rights docket](../knowledge/sources/RIGHTS_REVIEW_2026-11-22.md). 95/95 Python tests, 8/8 Node calculator tests and DOM smoke PASS; [Actual hosted Chromium regression](https://github.com/Duylamneuuu/apocalypse-AI/actions/runs/44972973233) PASS with stub model. No new AWS compute.

## Global source metadata and filters — K1.7 scoped (22 Nov)

**Owner clarification (2026-11-22): global product, Vietnamese-led.** LastSignal is intended for people worldwide; Vietnamese is a priority language, not an audience restriction. Keep Qwen V2 primary and the English-first Lite candidate pending evidence. Language and publisher jurisdiction are separate; do not imply any source applies worldwide or to a user's location without independent contextual review. Default to an all-regions catalog, no geolocation or inferred jurisdiction. Review applicable local context, not just Vietnam. This does not change web/library-first priority or independent review, training, device and release gates. 22 link-only records; region and language selectors default All, combined with local search, display source country/language and unreviewed applicability; no geolocation or storage. 97/97 local Python tests and 8/8 Node, DOM smoke PASS; [Real Chromium CI](https://github.com/Duylamneuuu/apocalypse-AI/actions/runs/44973721594) PASS. Full multilingual app and approved original corpus NOT implied. [Evidence](../knowledge/sources/GLOBAL_SCOPE_2026-11-22.md).

## K1.3 globally scoped original-source approval contract (22 Nov)

Separate manual browse and ordinary AI-context indexes: region-specific / manual-only original sources never enter chat context. Independent scope evidence required; context use requires separate evidence and general non-location-specific ordinary scope; missing fields fail closed. Original cards/search/citations show provenance scope. 102/102 local Python regression, 8/8 Node and DOM smoke PASS; [Hosted actual Chromium synthetic fixture regression](https://github.com/Duylamneuuu/apocalypse-AI/actions/runs/44974326624) PASS. No real original or model quality claim. [Evidence](../knowledge/approved/SCOPE_CONTEXT_CONTRACT_2026-11-22.md).


## 2026-11-23 R26 web consolidation

See [scoped recheck](../docs/R26_WEB_CONSOLIDATION_2026-11-23.md): six PR #29 files carried forward, 22/22 focused Python + 8/8 Node calculator + client DOM PASS, eight actual default no-model loopback GETs HTTP 200. Current Chromium recheck could not launch in the restricted execution environment; no real model or physical device test. Actual approved original corpus remains 0; source review and W1.7 still pending.
