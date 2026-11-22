# EXP-014 A — failed before inference, script defect confirmed

Job `lastsignal-cpu-base-ab-20261122-a` ended **Failed**, 431 billed CPU seconds. The data and V2 artifact verified, runtime built, and base reconstructed with exact actual EXP-007 source and GGUF hashes. The guard nevertheless aborted at `verify_base_identity`: the checked-in expected source tensor digest omitted two hex characters (62 rather than 64). This is a code defect, not an AWS, model or quantization failure. Raw response object hash `44136fa355b3678a1146ad16f7e8649e94fb4fc21fe77e8310c060f61caaff8a`, **0 replies**. No inference scores. See [failure evidence](failure_a.json).

Corrected code restores the actual independently verified expected digest, reports named failed checks, and tests literal independent EXP-007 hashes and 64-character lengths. All 12 local tests pass; identity validation remains strict. Job name is now taken from the explicitly specified environment so separate runs cannot overwrite A evidence.

Postflight 0 active EC2, training/processing jobs or endpoints; 8 grants, $217.91 posted / $216.724972 estimated. Actual per-run usage/credit not yet posted. No new training or GPU.

**Separate corrected run B:** after confirmed exact root cause, correction/test and zero-active postflight, authorize one manually justified bounded rerun on a distinct job/key prefix (not an unexamined automatic retry). Same original frozen dataset and all model/decoding/scoring settings; no change to prompts or selection. No additional rerun if B fails. Job `lastsignal-cpu-base-ab-20261122-b`, 2400 s CPU cap.
