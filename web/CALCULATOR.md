# W1.6-CALC — model-independent offline arithmetic

**Scope:** ordinary numerical expressions only, separate from the chatbot. This is usable alongside either model candidate; no training, raw model performance improvement or translation integration is claimed. No operational advice, units, natural-language interpretation or domain-specific formulas. The existing chat routing, source rules and safety checks are unchanged.

Open **Máy tính offline** from the local web app. It opens a separate tab so unsaved chat remains in memory. `GET /calculator` serves the page, `GET /calculator.mjs` serves a local script; no third-party assets, model connection, cloud API, storage or logging of entered expressions. Once loaded it is entirely client-side. The calculator asset response disables caching and sets a restrictive CSP (including `connect-src 'none'`). This is not a new app mode or a claim about emergency usability.

### Behavior

- +, -, ×, ÷, * and /; parentheses, unary signs, and decimal comma or dot. No thousands grouping, units, text commands, exponentiation or percentage notation.
- Exact reduced rational integer arithmetic using BigInt, not floating-point arithmetic or eval. Exact terminating decimal when representable within 18 decimal digits; otherwise exact fraction plus explicitly labeled rounded decimal to at most 12 places.
- Strict bounds: 120 input chars, 18 digits per number, 12 nested parentheses, magnitude cap on reduced numerator/denominator; invalid input and division by zero do not produce a successful result. Editing or reset clears old output.
- The calculator does not prove assumptions or AI reasoning correct. User enters the numeric expression manually.

### Evidence (22 Nov 2026 Vietnam time)

- `node --test web/test_calculator.mjs`: **8/8 PASS** (including 400 deterministic integer-pair checks and additional decimal/fraction/error cases).
- `node web/test_client_dom.mjs`: PASS existing DOM smoke.
- Existing full Python CI test list with added calculator asset check: **88/88 PASS**, local Python 3.12.14, Node 24.22.3. HTTP regression ensures assets respond without calling model or outside network.
- Local Chromium attempt blocked at process startup by environment permission (socket EPERM); no local real-browser PASS claimed. Added exact-path browser scenario to `web/test_browser_e2e.mjs` in existing GitHub Actions Chromium job; verifies new tab, decimal/fraction/error/reset and no requests/model calls after browser goes offline following local asset load. CI completed SUCCESS; see below.
- No AWS compute, no model weights/training, no Android device work. M2.6/M2.7 independent model holdout/gates remain open. Entire calculator is explicit/manual, not plugged into generation or document retrieval.

## Hosted browser acceptance

[Hosted CI #44952799894](https://github.com/Duylamneuuu/apocalypse-AI/actions/runs/44952799894) **SUCCESS** on source commit `b9d82454e51fd11e742e9539d4755c9cc775103a`: local-web regression and real Chromium job both PASS, including standalone calculator new-tab, offline-after-load decimal/fraction/division-by-zero/reset and no model calls/network after asset load (chat model in other scenarios is a stub). This is an actual browser integration result, not model inference or Android.
