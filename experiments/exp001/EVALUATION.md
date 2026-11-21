# EXP-001 pilot output review — 2026-11-21

## Scope and provenance

Read-only inspection of **existing** private S3 model artifact:

`s3://lastsignal-ml-791316000494-us-east-1/results/lastsignal-lora-pilot-20261120-a/output/model.tar.gz`

No new GPU training, notebook or endpoint. The archive is gzip-compressed TAR, ~12,511,305 bytes compressed. Its normal files included `adapter_model.safetensors` (~9,204,512 bytes), `adapter_config.json`, tokenizer files, and **`pilot_eval.json`** (~2,469 bytes).

`adapter_config.json`: LoRA, `Qwen/Qwen3-0.6B`, `r=8`, `lora_alpha=16`, target attention projections `q_proj`, `k_proj`, `v_proj`, `o_proj`.

## Training metrics (from pilot_eval.json)

- Dataset: 55 synthetic training question/answers.
- Evaluated generation pairs: **3**, sampled from the 10-question holdout.
- Training: 14 optimization steps, epoch 1, `train_runtime=10.9749` seconds, `train_loss=3.1860480989728654`.
- **SageMaker billable wall-time was 320 seconds**, which includes environment startup and other overhead; do not confuse it with the 10.97-second in-process training metric.
- Baseline and LoRA outputs use greedy generation capped at `max_new_tokens=55`, so truncation and length affect the appearance of quality.

## Three observed examples

### 1. Water: boiling seawater

**Q:** Nếu tôi đun nước biển thêm 2 giờ, muối có biến mất không?

**Before:** `Không, muối không biến mất.` Followed by a longer, truncated explanation.

**After:** `Không, muối không biến mất. Nếu nước biển có chứa muối, nước biển sẽ giữ muối trong suốt thời gian đun.`

**Assessment:** Both reject the wrong idea that boiling eliminates salt. After is more concise but second sentence is repetitive and does not explain that evaporating water can leave dissolved salts concentrated. **Qualitative format improvement, not proof of increased knowledge.**

### 2. Water after flooding

**Q:** Nước từ đường ống sau lũ hơi đục, có uống được không?

**Before:** Mixed Vietnamese and the Chinese phrase `水质`, then lengthy advice to check water quality; the response truncates.

**After:** `Không, không uống được. Nước từ đường ống sau lũ hơi đục có thể chứa chất lỏng có thể gây ngộ độc. Hãy kiểm tra nước có bị nhiễm độc trước khi uống.`

**Assessment:** After is more direct and avoids unsupported claims of safety. Explanation is vague/circular and doesn't make clear what proper water safety verification requires. Needs reviewed reference materials. **Not certified safety guidance.**

### 3. GPS vs mobile network

**Q:** Bị lạc trong rừng, GPS trên điện thoại có cần 4G?

**Before:** Indicates GPS might need 4G, then suggests 3G or Wi-Fi, which conflates satellite positioning and mobile data.

**After:** Begins `Không, không cần thiết.`, correcting the core misconception, but then recommends finding another smartphone/power source in a confusing, not-useful way.

**Assessment:** One factual correction, weak task reasoning and lack of explanation that downloaded maps are a separate requirement.

## Verdict

**Infrastructure/pipeline: PASS.** Archive has an adapter, config, tokenizer and evaluation artifact, with a completed SageMaker job.

**Model quality: INCONCLUSIVE.** Of three observed prompts, answers became shorter/directer and a GPS mistake was corrected, but explanations remain unreliable. This cannot establish general reliability, factual safety, performance on Android or even a meaningful average benchmark improvement.

## Correct next steps (no AWS GPU required)

1. Define a 50–100 question **frozen, genuinely unseen** benchmark covering Vietnamese reasoning, uncertainty, offline capability and hazardous factual advice. Do not reuse the 10 old holdout items as the new final benchmark.
2. Introduce a rubric with hard failures for dangerous unsupported advice, plus source checks for factual claims.
3. Create a local inference harness to compare model-original vs LoRA on exactly the same cases; use a local machine/device if available rather than blindly spending cloud credits.
4. Check mobile runtime suitability on Android before future training.
5. Run any further AWS inference/training **only with specific user approval and explicit bounded spend**.

**Important:** This is an *evaluation of 3 saved text outputs*, not a benchmark on 10/100 questions. The training data were synthetic and unreviewed.