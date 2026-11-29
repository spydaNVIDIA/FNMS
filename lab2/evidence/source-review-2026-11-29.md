# Independent source review: live trial 5

Reviewer: **Codex, AI-assisted**. Review date: **2026-11-29**.
Run: `5ccbeeab-a708-4ab6-8977-489efaf4e368`.
The student has **not** completed the required hand-check through this review.

The original researcher returned five findings and the deployed verifier returned
five completed verdicts. The immutable worker responses are recorded in
`researcher-run5-completed-replay.json` and
`verifier-run5-completed-replay.json`. Neither response was edited for this review.

| Finding | Recorded verdict | Independent review |
| --- | --- | --- |
| GR00T N1.7 GA and backbone | unsupported | Licensing qualification remains indeterminate; not counted as a definite error. |
| OpenVLA OFT release date and improvements | supported | One clear semantic false positive: the announcement date does not establish the asserted exact release date. |
| GR00T N1.5 description | unsupported | Apparent false negative against the independently reviewed mirror description. |
| OpenVLA REST API serving script | unsupported | Apparent false negative against the independently reviewed README. |
| OpenVLA BridgeData evaluation instructions | supported | Correctly supported by the explicitly dated documentation update. |

There are **2 supported, 3 unsupported, and 0 unreachable** labels in this run.
The review finds **1 clear semantic error, 2 apparent false negatives, 1 correct
supported verdict, and 1 licensing qualification that remains indeterminate**.
These categories total five; the two apparent false negatives are not silently
promoted to definite same-content model errors.

## Source reasoning

The [NVIDIA README](https://github.com/NVIDIA/Isaac-GR00T/blob/main/README.md)
explicitly confirms the N1.7 general-availability release and backbone. It
distinguishes the Apache 2.0 code license from the NVIDIA Open Model License for
weights. The claim's broader open-source wording needs qualification. Its rejection
is defensible, but the verifier returned no reason establishing why it rejected it.

The [upstream OpenVLA README](https://github.com/openvla/openvla) supports the OFT
performance improvements. Its March 3 entry describes an already recent release,
which does not establish that the release happened on that exact date. The returned
evidence is a real quotation, yet it does not establish every part of the claim.
This is an example of why substring validation does not establish entailment.

The [SourceForge mirror description](https://sourceforge.net/projects/nvidia-isaac-gr00t.mirror/)
states the N1.5 model's purpose, multimodal inputs, and architecture. Those details
support the submitted claim in the independently reviewed page. The mirror is
unaffiliated with NVIDIA, so citation support does not settle source reliability.

The [ptrkdy OpenVLA README](https://github.com/ptrkdy/openvla/blob/main/README.md)
explicitly describes the serving script and robot-stack integration. The claim
text is supported. The date embedded in its identifier is not established by that
paragraph, although the claim text itself does not assert the date.

The [EIT OpenVLA README](https://github.com/EIT-Humanoid-Robotics-Lab/openvla/blob/main/README.md)
explicitly dates the added evaluation instructions and identifies the relevant
BridgeData robot evaluations. Its supported label matches the submitted claim.
Both latter repositories are copies under other accounts, and these longstanding
features are weaker choices for a tracker seeking recent primary-source updates.

## Limits and required follow-up

The review opened sources independently. It did not recover the original
Render-fetched bytes, the model's 14,000-character source context, or rejected
model output. Unsupported replies have null evidence and no per-claim explanation.
Different page content, truncation, source interstitials, semantic mistakes, or
rejected quotations are possible mechanisms; none is established by this audit.
The two source-support disagreements therefore remain apparent false negatives.

This reviews every unsupported claim in trial 5 and both of its supported claims.
It does not replace the required random sample of ten supported claims across
completed runs, nor the student's own review. Detailed source identifiers and
blank student judgment fields are in `source-review-2026-11-29.json`.
