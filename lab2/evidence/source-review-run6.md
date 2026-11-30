# Independent source review: live trial 6

Reviewer: **Codex, AI-assisted**. Review date: **2026-11-29**.
Run: `39ca6bfb-7568-4a94-90a0-0a74c9c74b0e`.
This is preparation for the student's hand-check, not a claim that it is complete.

The final report is **partial**. The researcher exhausted its model-step budget
after saving three findings; the verifier failed with `provider_bad_response`.
All three published claims are **unverified**, with null evidence. There are no
completed semantic verdicts to score. None of these claims contributes to the
required supported/unsupported audit population, and the wrong-verdict count is
not applicable rather than zero.

| Claim | Published label | Independent source assessment |
| --- | --- | --- |
| OpenVLA 7B, June 2024, MIT license | unverified | The full claim is not supported without a licensing qualification. |
| Octo architecture, release year, model size, training data | unverified | Supported for Octo-Base; the family also includes a smaller checkpoint. |
| SmolVLA 450M, LeRobot access and license | unverified | The cited comparison leaves checkpoint licensing to be verified separately. |

The [cited OpenVLA profile](https://www.jimmyresearch.com/entities/openvla/)
repeats a broad MIT-licensed-model description near its beginning. Its later
license and limitations sections distinguish the code license from the weights'
Llama 2 restrictions. The [official README](https://github.com/openvla/openvla/blob/main/README.md)
confirms that distinction. A quotation from the introduction alone would miss
material context on the same page. This is also a limitation of relying on a
secondary summary rather than the original project.

The [cited Octo catalog](https://robotics.growbotics.ai/projects/foundation-models/octo)
supports the listed properties but distinguishes the Base and Small checkpoints.
The [official README](https://github.com/octo-models/octo/blob/main/README.md)
confirms that these have different parameter counts. The report title identifies
the Base-sized model; the standalone claim should name that version directly.
Both findings combine several factual properties, making precise support harder
to evaluate than one atomic claim would be.

The [SmolVLA comparison](https://www.physicalaifield.com/blog/robot-foundation-models-explained/)
identifies the compact model and public LeRobot access but directs readers to
check checkpoint terms. The [official announcement](https://huggingface.co/blog/smolvla)
confirms the model size and identity, and the
[model card](https://huggingface.co/lerobot/smolvla_base) lists Apache 2.0. These
additional sources support the underlying facts, but their content cannot replace
what the researcher's actual citation establishes. Public availability alone
does not specify licensing terms.

The original remote worker's fetched bytes and truncated model context are not
part of this source review. Any later error assessment must distinguish what the
independently opened citation supports from an unproven explanation of why the
worker might have concluded. This review assigns no semantic verdict to any of
these unverified claims and does not modify the historical report. Student
judgment fields remain blank in
`source-review-run6.json`.
