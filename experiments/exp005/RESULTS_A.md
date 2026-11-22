# W1.2-CPU / EXP-005 attempt A — partial compatibility, browser blocked

**Observed:** SageMaker `lastsignal-cpu-web-smoke-20261121-a` terminal **Failed**, 335 billable seconds, because Chromium dependency installation failed after actual model inference. Started 10:54:41 UTC, ended 11:00:16 UTC. Runtime program 231.465s.

- Independent source Git blobs: main `3d93cc581f33adcbcaa3e61f2ba62b0bf48d30d9`. Private archive **386,138,089 bytes**; verifier result **INDEPENDENT_ARTIFACT_BYTES_VERIFIED**, GGUF 396,704,608 bytes and SHA256 `29e7b53c8385e11f11d51b18980a5574628291859c5b41c7a9ababeff9f9a353`, exact EXP-004 export report inspected.
- Built actual llama-server at pinned revision `418fe97b5f01b11eeb89f30d8a0459433edbf1d2`, GNU 11.4.0, x86_64 Linux, 8 logical CPUs. Both local health endpoints ready, 25 draft cards and 0 approved original documents/passages.
- Actual ten-case API runner: **6/10 accepted direct model replies**, mean 3.684 s, median 3.787 s. Three guard replies were wrongly classified as errors by the harness because the fixed warning legitimately returned a public reference; one true HTTP 400 on arithmetic. No accuracy score or approved safety claim. CO case in attempt A invoked the model and needs guard regression.
- Browser: Playwright dependency installation failed with apt inability to create /tmp/apt.conf files; printed signature error was consequent to failure to write the temporary config. No Chromium run or screenshot. Do not claim browser acceptance.
- Processes stopped by the runner. Post-attempt check: 0 active EC2, 0 active training/processing jobs, 0 endpoints; eight grants posted $217.91, estimated $217.39. Actual 21 Nov Usage/Credit not reconciled yet.
- Private raw evidence: `results/lastsignal-cpu-web-smoke-20261121-a/evidence/` on project S3 (summary, privately retained replies and logs). Never copy weights or raw potentially unsafe replies to Git.

**Remediation:** fix the smoke's guard citation discrimination and UI source label, guard the specific missed CO phrasing, explicitly disable Qwen thinking for concise chat, retain actual bridge errors, correct ephemeral /tmp permissions rather than disable apt verification. Retry as separate job B with same exact weights and no training. 15 local regression tests + Node DOM smoke PASS. 
