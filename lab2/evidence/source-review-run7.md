# Independent source review: live trial 7

Reviewer: **Codex, AI-assisted**. Review date: **2026-11-29**.
Run: `d7e6a1f8-606b-44d1-abc9-c0d0da0f8b3e`.
The persisted report contains four findings and completed verification; the run
is partial because the researcher exhausted its step allowance before reaching K=5.

| Claim | Actual verdict | Independent source assessment |
| --- | --- | --- |
| SmolVLA 450M has 450 million parameters | unsupported | Model designation conveys the size conventionally; an apparent false negative, with notation/context uncertainty. |
| OpenVLA has 7 billion parameters | supported | Correct at the primary project's stated rounded precision. |
| pi-zero has more than 3 billion parameters | supported | Citation reports that size, but the claim omits its certainty hedge. |
| LeRobot hosts 58,000 datasets | unsupported | Citation supports a rounded, dated count; exact equality and current count remain unestablished. |

The [SmolVLA comparison](https://www.physicalaifield.com/blog/robot-foundation-models-explained/)
uses the size in a model name. The [OpenVLA project](https://openvla.github.io/)
explicitly states its size. The [pi-zero glossary](https://claru.ai/glossary/foundation-model-robotics)
is secondary and qualifies its assertion as reported. None of these narrow claims
establishes a new release date or resolves model-license terms.

The exact [TechTimes article](https://www.techtimes.com/articles/317129/20260525/open-source-robotics-ai-reaches-inflection-point-lerobot-hub-surpasses-58000-datasets-one-year.htm)
was available through its search-indexed text after direct access failed. Its
May count exceeds 58,000, with later rounded shorthand. LeRobot's infrastructure
role is a topic-selection weakness for a list of models, independently of whether
the dataset-count claim is supported.

This review establishes **one clearly correct supported verdict**, **one supported
verdict with a certainty qualification**, and **two apparent false negatives with
precision or context limits**. Zero definite errors established does **not** mean
zero errors occurred. The report does not retain the worker's full fetched pages
or reasons for unsupported labels, so it cannot establish a failure mechanism.

This is AI-assisted review of all four genuine claims, not the required student
hand-check or random supported sample. Both supported and both unsupported
instances remain in the declared evaluation population. Exact claim IDs, original
verdicts/quotations, a final-report hash, and blank student judgment fields are in
`source-review-run7.json`. Historical report labels were not changed.
