# Work local-runtime attempt — M1.3 → M1.4 → W1.2

**Date:** 2026-11-21, 10:13 UTC (17:13 Vietnam).  
**Baseline:** main `3d93cc581f33adcbcaa3e61f2ba62b0bf48d30d9`  
**Decision:** **BLOCKED — transfer and runtime unavailable in this Work session.** No real GGUF inference or safety/quality evaluation was performed.

## Observed evidence

| Check | Actual observation |
| --- | --- |
| AWS Core S3 HeadObject (us-east-1) | Success for the exact EXP-004 private archive key from [the handoff](WORK_M1_W1_HANDOFF.md); ContentLength **386,138,089** bytes, ContentType `application/gzip`, LastModified `2026-11-21T05:37:56+00:00`. This is metadata, not downloaded bytes. |
| Work local shell: `getent ahosts <exact S3 bucket endpoint>` | Exit **2**, no addresses returned. |
| Work local shell: `getent ahosts github.com` | Exit **2**, no addresses returned. |
| Work Cloud Browser, exact S3 Console bucket/prefix | **HTTP 403**, visible “Site Unavailable — Unable to access this site.” No sign-in or download was possible. This is a browser access limitation, not evidence of an IAM GetObject denial. |
| Local runtime | Linux x86_64 (Debian 13 browser build), 9 logical CPUs, approx. 9.7 GiB RAM, approx. 18 GiB free workspace storage; Python 3.12.14 and Chromium 156.0.8078.79 available. `command -v aws`, `cmake`, and `llama-server` returned no executable. Python `boto3` and `llama_cpp` are not installed. |

AWS Core read-only metadata call: `HeadObject(Bucket=<private EXP-004 bucket>, Key=<exact EXP-004 key>, region=us-east-1)`; returned API call status success. No archive bytes were received, no credentials or signed URLs recorded, and no new AWS resources were created.

## Task status

| ID | State | Evidence / next requirement |
| --- | --- | --- |
| M1.3 | **BLOCKED** | Metadata access succeeded; the Work shell and Cloud Browser could not access/download the actual S3 object. Need an authorized private transfer route. |
| M1.4 | **NOT RUN — blocked on M1.3** | `web/verify_exp004_archive.py` cannot independently validate a missing archive. Expected manifest SHA256 is not an observed local hash. |
| M1.5 | **NOT RUN** | No actual local model executable or verified GGUF. |
| W1.2 | **NOT RUN — blocked on M1.4 and local runtime** | Launcher, 10-question smoke runner, browser chat/follow-up/export/modes and real-model screenshot were not executed. No timings or generated replies exist for this attempt. |

## Resume

Use an authorized desktop/Work runtime with the private archive available locally outside Git and either the pinned official llama.cpp source/build tools or a trusted compatible official llama-server binary. Follow [WORK_M1_W1_HANDOFF.md](WORK_M1_W1_HANDOFF.md) from step 1. Do not substitute a base model or synthetic fixture, skip the exact SHA256 check, publish the weight, create a public download link, or treat a metadata check as independent file verification.

**Cost:** read-only metadata check; no GPU, endpoint, training, or resource creation. No download completed. No new cost estimate or Billing/Usage/Credit reconciliation was performed. Existing billing gate remains pending. Android and public release remain on HOLD.

**Next action:** M1.3 (WORK/owner), arrange sanctioned private archive transfer and a compatible local inference runtime. Then M1.4 and W1.2, with actual recorded outputs and browser evidence.

## Follow-up: direct connector permission confirmed (2026-11-21)

AWS Core `GetObject` with `Range: bytes=0-0` on the same private EXP-004 key succeeded: `ContentLength=1`, `ContentRange=bytes 0-0/386138089`, body present. This confirms actual object-read permission through the connector, not transfer of the archive to Work. The connector and Work local filesystem remain separate; there is no supported full archive handoff in this Work session. No signed URL or credentials were created or recorded.

### Portable desktop fallback

The new [runner](../web/run_desktop.py) uses either an owner-downloaded local archive or an explicitly requested existing authorized AWS CLI. It checks the archive length, runs the existing strict verifier, starts the real llama-server and bridge on loopback, records the 10 Vietnamese API replies privately and opens the browser for manual acceptance. It requires a trusted local official llama-server binary. Five preparation-only unit cases passed in the Work shell (Python 3.12.14); no actual archive, model inference or Windows execution was performed. M1.3/M1.4/W1.2 remain BLOCKED until a compatible authorized desktop runtime completes those steps.
