# Work handoff — M1.3 → M1.4 → W1.2 (REAL model on WEB)

**Latest scope:** 2026-11-21. **Owner specifically requests web app and complete offline docs before Android.** Keep Qwen3-0.6B; no V3 training, no new GPU, no public S3 link. Read [MASTER PLAN](MASTER_PLAN.md), [WEB-FIRST PLAN](WEB_FIRST_PLAN.md) and [EXECUTION BOARD](EXECUTION_BOARD.md) first.

## Latest Work attempt (2026-11-21)

**BLOCKED:** [observed access/runtime evidence](WORK_LOCAL_ATTEMPT_2026-11-21.md). S3 HeadObject succeeded, but the Work shell cannot resolve the exact S3 endpoint or github.com, and the Work Cloud Browser returned HTTP 403 “Site Unavailable” for the S3 Console. No archive was received. AWS CLI, cmake and llama-server are absent in this runtime. The original procedure below is still valid in an authorized runtime with actual file access and a compatible llama-server. M1.4/W1.2 were not executed; the expected manifest hash is not independently verified.

## Owner's current choice: AWS CPU alternative

Owner explicitly chooses cloud-only CPU, no laptop. The [bounded W1.2-CPU experiment](../experiments/exp005/RESULTS.md) **completed**: exact private archive/hash verification, 10/10 real API replies, 9/9 real Chromium checks on AWS CPU. Model factual quality remains weak; no Work/physical desktop result. [EXP-006](../experiments/exp006/RESULTS.md) subsequently completed 18 ordinary paired cases and 30 static guard checks; model quality remains research-only. New link-only 19-source catalog is not an offline approved corpus. Next main M2.2, then ordinary baseline/quality gates; K1.2/K1.6 auxiliary. Work transfer remains blocked; the following portable desktop fallback remains available only if needed later.

## Portable one-command desktop fallback

The connector's `GetObject` with `Range: bytes=0-0` succeeded on the exact private archive. This proves connector object-read access but not transfer to Work. Use an authorized local Windows/Linux/macOS checkout and a trusted official llama-server compatible with the machine. No new AWS compute or public link is needed.

On Windows (PowerShell) from repo root, after the owner privately downloads the exact S3 archive through their normal Console session:

```powershell
python -m web.run_desktop --archive "$env:USERPROFILE\Downloads\model.tar.gz" --llama-server "C:\llama.cpp\build\bin\Release\llama-server.exe"
```

Or, only where an AWS CLI identity is already authorized for the correct account, use `python -m web.run_desktop --download-s3 --llama-server "C:\llama.cpp\build\bin\Release\llama-server.exe"`. Override the binary path with the actual local path. The script never signs in or requests keys. It verifies the 386,138,089-byte archive and exact GGUF hash/report, launches both loopback services, records 10 real API replies and timings to an exclusive private run directory, then opens the browser. Leave the terminal running for UI follow-up, export and mode checks; Ctrl+C shuts down. Default private directory: `~/lastsignal-private/exp004` (outside the checkout). Preserve only sanitized summary evidence in Git. Preparation tests 5/5 passed; full model run and Windows execution remain unverified.

## Why Work is appropriate NOW

Chat/GitHub connectors have independently confirmed the private S3 artifact exists, and the real Chromium browser app/bridge integration passed seven scenarios **with a fake model**. The Chat container cannot download S3/GitHub assets over DNS. Work can use its connected/cloud computer and browser to navigate the authorized AWS S3 Console, download the archive and actually execute the Q4 GGUF on localhost **if** account/session/runtime access is available. That is the outstanding task; do not repeat the already-passed fake-model tests as proof of true AI inference.

This is not a request to create an AWS GPU instance. Research model is ~396.7MB raw; CPU llama-server on a capable workstation or cloud computer is acceptable and should be tested with actual timings.

## Verified private artifact details (READ ONLY)

- AWS region: **us-east-1**
- Bucket: \`lastsignal-ml-791316000494-us-east-1\`
- Key: \`results/lastsignal-gguf-export-20261121-a/output/model.tar.gz\`
- S3 object size: **386,138,089 bytes**, checked 2026-11-21 10:02 UTC.
- Job: \`lastsignal-gguf-export-20261121-a\`, SageMaker **Completed**.
- Inside TAR: \`lastsignal-v2-q4_k_m.gguf\`, expected **396,704,608 bytes**, SHA256:
  \`29e7b53c8385e11f11d51b18980a5574628291859c5b41c7a9ababeff9f9a353\`.
- Inside TAR: \`export_report.json\`.
- Pinned llama.cpp source revision: \`418fe97b5f01b11eeb89f30d8a0459433edbf1d2\`.
- Experimental research model, known severe errors in safety-related answers. **Never imply survival advice is verified.**

## Work procedure (single main task; proceed until a real permission blocker)

### 1. Get an authorized private copy — M1.3

Use the user's connected AWS account/session, AWS S3 Console or an already-authorized AWS CLI profile. A Console download requires a logged-in session; if access is missing, report the exact blocker rather than asking the user for raw AWS access keys in chat.

For example **only in an authorized CLI environment**, from a local directory **outside** the Git repo:

\`\`\`sh
mkdir -p "$HOME/lastsignal-private/exp004"
aws s3 cp "s3://lastsignal-ml-791316000494-us-east-1/results/lastsignal-gguf-export-20261121-a/output/model.tar.gz" "$HOME/lastsignal-private/exp004/model.tar.gz" --region us-east-1
\`\`\`

If the cloud computer can use the S3 Console but not AWS CLI, click Download for that exact object and place it in the private directory. Do **not** copy/archive the binary into GitHub or a public website, and never persist a presigned URL or access key in logs, PRs or chat.

### 2. Independently verify and unpack — M1.4

This new standard-library-only verifier streams TAR members safely, checks GGUF size/hash, source job report, base/adapter/llama.cpp revisions and smoke exit code. It refuses path traversal, symlinks, duplicates, incomplete reports and overwriting an existing model.

\`\`\`sh
python web/verify_exp004_archive.py \
  --archive "$HOME/lastsignal-private/exp004/model.tar.gz" \
  --output-dir "$HOME/lastsignal-private/exp004"
\`\`\`

Expected result: \`INDEPENDENT_ARTIFACT_BYTES_VERIFIED\`, \`lastsignal-v2-q4_k_m.gguf\`, and \`exp004_verification_summary.json\`. **This verifies bytes/provenance only**, not that your runtime can execute the model or that its answers are correct. If it fails, do not skip the checksum or regenerate weights; inspect the exact error.

Windows PowerShell: create \`C:\LastSignalPrivate\exp004\` manually and run:

\`\`\`powershell
python web/verify_exp004_archive.py --archive "C:\LastSignalPrivate\exp004\model.tar.gz" --output-dir "C:\LastSignalPrivate\exp004"
\`\`\`

### 3. Install a local llama.cpp runtime and test real web chat — W1.2

On a compatible Linux/macOS computer, use official \`llama.cpp\`, ideally at the exact pinned commit:

\`\`\`sh
git clone https://github.com/ggml-org/llama.cpp.git "$HOME/llama.cpp"
git -C "$HOME/llama.cpp" fetch origin 418fe97b5f01b11eeb89f30d8a0459433edbf1d2
git -C "$HOME/llama.cpp" checkout --detach 418fe97b5f01b11eeb89f30d8a0459433edbf1d2
cmake -S "$HOME/llama.cpp" -B "$HOME/llama.cpp/build" -DCMAKE_BUILD_TYPE=Release -DGGML_CUDA=OFF -DLLAMA_CURL=OFF
cmake --build "$HOME/llama.cpp/build" --target llama-server -j 4
\`\`\`

Then from the code repo root:

\`\`\`sh
python web/launch.py \
  --model "$HOME/lastsignal-private/exp004/lastsignal-v2-q4_k_m.gguf" \
  --llama-server "$HOME/llama.cpp/build/bin/llama-server"
\`\`\`

The launcher checks the exact GGUF hash before binding \`127.0.0.1:8080\` (model) and \`127.0.0.1:8000\` (web bridge). Browse \`http://127.0.0.1:8000/\` **on that same computer**. A web app hosted on Vercel cannot automatically call someone else's localhost.

If Windows, use a trusted prebuilt \`llama-server.exe\` or build the pinned source with suitable Windows compiler; pass \`--llama-server "C:\...\llama-server.exe"\`. No CUDA/GPU is required. Check initial inference time on actual hardware.

### 4. Collect reproducible real-model evidence — W1.2

With the actual model+bridge running, in a separate terminal run:

\`\`\`sh
python web/real_model_smoke.py --output "$HOME/lastsignal-private/exp004/w1-real-smoke.json"
\`\`\`

This runs ten short Vietnamese prompts against **the real localhost web API**, records raw responses and latency and labels high-risk questions for later source review. These outputs may contain incorrect emergency advice; **never auto-score them as correct or publish them as endorsed guidance**.

Also demonstrate the actual page in the browser: model-ready status, one user chat and a follow-up, manual JSON export, switching between AI-only/auto/library, and the proper **0 approved original documents** empty-state. Existing 25 cards remain clearly draft. Do not claim there are verified offline original documents yet.

### 5. GitHub evidence and exit conditions

If a real model run succeeds, add a non-secret **summary** to a task-specific PR in the same repo, linked from \`docs/EXECUTION_BOARD.md\` and \`docs/WORK_HANDOFF.md\`:
- Verified GGUF SHA256 and byte count from the actual downloaded copy;
- real llama-server binary/version/commit, CPU/GPU, OS, RAM where measurable;
- localhost status and at least 10 raw outcomes (keep raw potentially risky responses PRIVATE, publish only sanitized aggregate and notable faults);
- median/mean response time, failed prompts, clear distinction between direct model and safety-gate overrides;
- UI screenshot **from real GGUF inference**, clearly labeled, no keys or user credentials;
- source archive/report checks; no false claim of safety or legal reuse.

**Do NOT mark W1.2 DONE** if only synthetic fixture/mock-model testing succeeds. If transfers/permissions or runtime limits block the task, record \`BLOCKED\`, exact error, and return to Chat for no-GPU coding/library work. If no new source documents are licensed, continue showing 0 approved originals.

## Rules

1. Do **not** create another repository; development lives in \`Duylamneuuu/apocalypse-AI\`.
2. No new paid AWS GPU job, endpoint or presigned public artifact without separate explicit decision. S3 read/download costs can still exist, but no GPU training.
3. No mobile/Android app work, no public Hugging Face model release and no claim of authoritative emergency advice.
4. Branch + PR for verified work. Update Master Tracker #20 and linked Issue #13.
5. Work must not invent credentials, device measurements or completed evidence. Report a real access limitation instead.
