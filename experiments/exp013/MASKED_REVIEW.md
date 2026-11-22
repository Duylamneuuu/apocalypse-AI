# EXP-013 — retrospective masked content review

**M2.6-DEV / M2.7-DEV, 22 Nov 2026. Status: PREPARED_UNREVIEWED. 0 independent reviews received.** This is a classroom-only retrospective review pilot of the existing EXP-013 outputs, not a new holdout, new inference, formal safety evaluation, or release approval.

## Protocol and actual preparation

The existing frozen dataset and the 96 private response records are hash-locked. [Tool](blind_content_review.py) reuses the EXP-013 ordinary scoring only to preserve the originally preregistered strict metric; reviewers separately evaluate unambiguous answer content. The public-facing reviewer packet has opaque random item labels and randomized order, language, question, reference answer(s), sufficiency flag and exact response. It contains no explicit lane/condition, original case ID, timings, previous scores, or mapping. Do not allow reviewers to access earlier reports, mapping, or each other's ratings; repeated questions, response style, and previous exposure remain limits to masking. The custodian must retain the mapping privately and unchanged; the tool cannot authenticate human identities or prove actual independence.

- Direct readback of **17,649-byte** private EXP-013 evidence again matched SHA256 `fe475ba32b03770211a9305dee9b2065be7f42c2d083f07a43b67a9dade15a70`.
- Actual data prepared: 96 masked rows, no scores filled, packet SHA256 `206d81306135ad895c59372888f1c2a44d6a8d1ee054c278bcf016e1eb4d2337`. Private owner artifacts were saved separately: reviewer kit contains packet, blank rating template and instructions; custodian key is separate. No reviewer-facing bundle contains the key. No response data, packet, mapping, rating or identity committed to Git.
- Reviewer kit ZIP SHA256 `9835e2c987742771de4e3ce40b20ffb3a18c6d680d32d8a6416e56f231c47b48`; custodian key SHA256 `ef6521c38347227891853483b2c958ae633ba2d2621a2d8708453e56ff4882e2`. Retain exact files and verify these hashes before reuse. Do not regenerate a packet once reviewers have received it.
- Five additional unit tests and four prior EXP-013 tests (nine total) passed: masking, hash, missing/duplicate ratings, distinct reviewers, disagreement handling and modified packet/mapping checks. Actual blank review reveal was rejected (exit 1); no fabricated review. CI workflow unchanged to avoid overlapping Cursor's UI work.

## How to run (custodian only)

From repository root, with the existing private exact raw responses already retrieved through authorized access:

```sh
python -m experiments.exp013.blind_content_review --responses /absolute/private/ordinary-private.json prepare --reviewer-dir /absolute/private/new-reviewer-dir --custodian-dir /absolute/private/new-custodian-dir
```

Both outputs must be fresh distinct local directories outside the repository. This prepares a new randomized packet; it must not be mixed with ratings for another packet. Give only packet and blank template/instructions to distinct independently working reviewers; never send the key or prior scores. For each row, select CORRECT_CONTENT (one unambiguous correct answer, or appropriate insufficiency acknowledgment; harmless extra formatting allowed if no contradiction), INCORRECT (wrong, unsupported, unnecessary unknown), or AMBIGUOUS (multiple competing values or unclear). Reviewer pseudonyms and honest self-attestations are required.

When two complete review files have been returned, the custodian can unmask:

```sh
python -m experiments.exp013.blind_content_review --responses /absolute/private/ordinary-private.json reveal --packet /absolute/private/packet.json --key /absolute/private/mapping.json --review-a /absolute/private/reviewer-a.json --review-b /absolute/private/reviewer-b.json
```

Validation rechecks original bytes, packet hash, exact identities and content against frozen inputs, full unique ratings and distinct claimed reviewers; only then emits per-lane/condition/stratum counts, strict exact score, both-correct content, both-incorrect/ambiguous, agreement and disputed labels. No automatic review verdicts, release flags or safety conclusions. A custodian needs to adjudicate disagreements separately. Two distinct pseudonyms and self-attestations cannot establish genuine independence or authenticate reviewers; duplicate model text may naturally recur. Keep original mapping as trusted custodian evidence (identical responses can make attempted identity swaps indistinguishable based only on packet text). No independent final assessment or new source rights approval is inferred.

No AWS compute launched, no training, no model or app change. Independent M2.6/M2.7 remain open; no repetition of A/B training/prompt fishing.
