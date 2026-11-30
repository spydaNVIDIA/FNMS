# Trial 11 source and stale-result review

Run `32f8129f-26dc-4e53-9e37-974862fdbba3` ended **partial** with `provider_daily_quota` in the researcher. It published **zero fresh findings**. Its three displayed claims are the previous trial's ranking, each explicitly marked `stale: true` and `bucket: still`.

| Carried finding | Recorded verdict | Review provenance |
| --- | --- | --- |
| Octo Base: 93M, 2024 release, Hugging Face availability | unverified; no evidence | Identical to trial 10; release-year/version ambiguity remains. |
| π0/openpi checkpoint on Hugging Face | unverified; no evidence | Identical to trial 10; original distribution versus LeRobot qualification remains. |
| Octo-Base 1.5 public checkpoint | unverified; no evidence | Identical to trial 10; possible overlap with the first finding remains. |

The claim IDs, text, source URLs, verdicts, evidence, titles, summaries and ranking match trial 10 exactly. The existing [trial-10 source review](source-review-run10.md) supplies the source findings; no pages were fetched again for these stale copies.

The ledger contains only the researcher request: six charged model attempts, two fetches and 24,752 charged tokens. There is no verifier request or completed verifier judgment in this report. Accordingly, **the verifier-accuracy denominator is zero**; unverified is not a semantic verdict. These stale copies add nothing to the frozen nineteen-claim evaluation or the population of fresh unverified claims.

This trial provides real quota-failure and stale-fallback evidence. It does not demonstrate successful end-to-end V2.1 verification. [Structured review](source-review-run11.json) records the provenance and exclusions. The unchanged [terminal report](32f8129f-26dc-4e53-9e37-974862fdbba3/report.json) has SHA-256 `a08305ba2345cc1a4c06f57d47a176f3c5c736d557265f11ef923a7b043913aa`.
