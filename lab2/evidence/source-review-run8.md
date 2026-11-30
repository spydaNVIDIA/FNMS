# Independent source review: live trial 8

Reviewer: **Codex, AI-assisted**. Review date: **2026-11-29**.
Run: `f31c23b4-dcf5-4a9a-9cfb-c51bd54bc5a8`.
The final report is partial: the researcher saved five IDs at its 18-step limit
without accepted finish. Verification completed: **2 supported, 2 unsupported,
1 unreachable**. Original labels are preserved.

| Claim | Actual verdict | Independent assessment |
| --- | --- | --- |
| OpenVLA has 7 billion parameters and public checkpoints | unreachable | Secondary article supports both facts when independently read with a trailing slash; worker reachability remains unknown. |
| OpenVLA 7B checkpoint is public on Hugging Face | unsupported | Apparent false negative: upstream README directly supports availability; worker context/rejection reason unavailable. |
| SmolVLA has 450,046,176 parameters | supported | Correct for the identified base checkpoint's total, rather than every variant or trainable count. |
| GR00T N1 checkpoint is public on Hugging Face | unsupported | Apparent false negative with exact-path and checkpoint-interpretation qualifications. |
| SmolVLA was pretrained on 10.6 million frames | supported | Correct at the cited rounded precision. |

Sources: [Physical AI Lab](https://physicalailab.io/en/robot-foundation-model-guide/),
[upstream OpenVLA README](https://github.com/openvla/openvla/blob/main/README.md),
[AY-Robots](https://www.ay-robots.com/arena/smolvla),
[TechTimes article 317129](https://www.techtimes.com/articles/317129/20260525/open-source-robotics-ai-reaches-inflection-point-lerobot-hub-surpasses-58000-datasets-one-year.htm),
and [Voxel51](https://voxel51.com/glossary/smolvla).
The README was read through GitHub's connector and its blob hash recorded.
The TechTimes exact cited path returned 403; indexed text has the same article
ID/date/title with a slightly different slug. No observed redirect or identical
historical worker content is claimed.

There are **two source-consistent supported verdicts**, **two apparent false
negatives with context or access limits**, and **one indeterminate reachability
judgment**. Zero definite errors established does not mean zero errors occurred.
The report lacks full fetched pages and unsupported reasons, so this review cannot
establish whether semantics, excerpts, truncation, or page differences caused a
rejection. A later successful independent read does not disprove unreachable.

Five distinct IDs cover three model families. The two OpenVLA findings overlap
in checkpoint availability; the two SmolVLA findings split properties of one
model. This violates the application's stronger anti-splitting prompt and weakens
its real-top-K demonstration. The PDF requires ranked developments but does not
explicitly require K distinct model families or one property per claim. Different
substantive versions could qualify; repeated properties do not demonstrate that.

This AI review covers all five actual claims. It is not the required random
supported sample or student hand-check. Keep every original outcome in the declared
population and disclose overlap. Detailed original quotations, source limits,
final-report hash, and blank student judgment fields are in `source-review-run8.json`.
