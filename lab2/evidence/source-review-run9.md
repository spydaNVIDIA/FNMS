# Independent source review: live trial 9

Reviewer: **Codex, AI-assisted**. Review date: **2026-11-29**.
Run: `93c34902-b3ef-4fb4-964b-46db4075dbf5`.
The orchestration completed: accepted researcher finish, two supported Octo
variants, and one unsupported pi0_base claim. Original verdicts are preserved.

| Claim | Actual verdict | Independent assessment |
| --- | --- | --- |
| Octo-Base has 93M parameters and is public on Hugging Face | supported | Correct: the cited catalog explicitly gives both properties. |
| Octo-Small has 27M parameters and is public on Hugging Face | supported | Correct: the catalog distinguishes this smaller published artifact. |
| pi0_base is public on Hugging Face | unsupported | Apparent false negative: official documentation gives its path and model link; worker context remains unavailable. |

The [Growbotics page](https://robotics.growbotics.ai/projects/foundation-models/octo)
is secondary but supports both named checkpoint variants at rounded size
precision. The [LeRobot documentation](https://huggingface.co/docs/lerobot/en/pi0)
supports availability of `lerobot/pi0_base`; its linked
[public model card](https://huggingface.co/lerobot/pi0_base) was inspected separately
as corroboration, not substituted for the citation. Availability does not imply an
unrestricted license or establish a recent release date.

These are three distinct checkpoint variants across two families. The Octo claims
still combine size and availability, despite the stronger one-property prompt.
Their distinct variants make this different from trial 8's repeated checkpoint
fact. No exact release year is inferred from saved ID suffixes.

This review finds **two source-consistent supported verdicts** and **one apparent
false negative with worker-context limits**. The report does not preserve full
fetched pages or unsupported reasons, so a rejection mechanism is not established.
Zero definite errors established does not mean zero errors occurred.

This AI review is not the student hand-check. Original verdicts, supported
quotations, final-report hash, qualifications, and blank student fields appear in
`source-review-run9.json`. All three outcomes remain in the declared population.
