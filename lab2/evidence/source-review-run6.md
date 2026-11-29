# Independent source review: live trial 6

Reviewer: **Codex, AI-assisted**. Review date: **2026-11-29**.
Run: `39ca6bfb-7568-4a94-90a0-0a74c9c74b0e`.
This is preparation for the student's hand-check, not a claim that it is complete.

Two saved findings were available while research was running. Final verifier
labels have not been observed, so this review does not count wrong verdicts yet.

| Claim | Independent source assessment |
| --- | --- |
| OpenVLA 7B, June 2024, MIT license | The full claim is not supported without a licensing qualification. |
| Octo architecture, release year, model size, training data | Supported for Octo-Base; the family also includes a smaller checkpoint. |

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

The original remote worker's fetched bytes and truncated model context are not
part of this source review. Any later error assessment must distinguish what the
independently opened citation supports from an unproven explanation of why the
worker chose its label. Student judgment fields remain blank in
`source-review-run6.json`.
