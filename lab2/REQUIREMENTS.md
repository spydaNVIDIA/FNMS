# Assignment 2 requirement verification

This ledger maps the fourteen numbered requirements and seven self-tests in
`FNMS Fall 2026 Assignments 2.pdf` to implementation and observed evidence. The
seven-page PDF has no full weighted rubric. It explicitly assigns three points
to a real top-K report; software tests alone do not establish that empirical
requirement or a 100% grade.

The recorded baseline offline, database, and deployed HTTP checks below passed.
They predate the later verifier changes. V2.1 now passes 359 offline tests and
Ruff; V2 also passes 11 actual local HTTP checks. Later live diagnostics are
reported separately below. The
original nine genuine live trials are preserved: trials 5 and 9 completed,
and seven ended partial. Trial 5 has all three service logs exported. Trial 9
completed an explicit K=3 finish and remote verification in 433.351 seconds.
The measured idle-start diagnostic is saved. That frozen population contains ten
supported, nine unsupported, one unreachable, and seven fresh unverified claim
instances. All nineteen selected claims have source-review findings: 9 original labels
agree, 7 disagree, and 3 remain unresolved. Reasons and source links are recorded for
every row. Report-quality limitations and the missing supplemental run-8 remote export
are documented below.

Trial 10 subsequently ended partial after an accepted research finish because
the verifier hit its provider's daily quota. Its three unverified claims do not
alter the nineteen-row audit. A completed V1 verifier-only diagnostic improved
agreement on nine selected claims from 5/9 to 6/9 with no regressions, but retained
the exact-date false positive. The V2 three-case comparison scored 2/3 for each
arm, with one improvement and one regression. After fixing the date parser,
V2.1 correctly rejected that date in a separate live recheck against the same
source bytes. Trial 11 also ended partial on the 20B daily quota, before verification. A
successful complete run on final code and updated Render deployment remain
separate evidence gates; targeted diagnostics do not prove general accuracy.

## Evidence types and observed checks

The [final November 29 recheck summary](evidence/application-checks/final-recheck-2026-11-29.json)
records a baseline 225-test pass and clean Ruff result, plus
[11/11 actual HTTP checks](evidence/application-checks/http-final-recheck-2026-11-29.json),
[6/6 deployed Render checks](evidence/application-checks/render-final-recheck-2026-11-29.json),
and [40/40 browser comparisons](evidence/application-checks/browser-final-recheck-2026-11-29.json)
across saved live trials 5, 7, 8, and 9. The browser had no JavaScript errors,
reloads, or polling after terminal-history refresh. No model/search calls were
made. These are fresh software checks, not additional live research trials or
a new controlled cold-start measurement. Those checks cover the application and
worker code used for trials 7–9, before the later V1/V2 revisions; earlier live
trials also span development revisions.

- **Automated tests:** `tests/test_*.py` uses controlled model, source, transport,
  and database responses. The baseline full suite passed **225 tests** with local
  socket permission, including structured-output and finish-path corrections. It made
  no provider requests. README records any later final-suite result.
- **Actual worker HTTP:** [http-2026-11-29.json](evidence/application-checks/http-2026-11-29.json)
  records **11/11 checks passed** against running services. These deliberately
  non-spending requests test both workers' authentication, validation, replay,
  conflict, and tiny deadlines. The baseline check used the local researcher and
  deployed Render verifier; the newer V2 check used both local workers.
  Reproduce with `tests/trials.py`.
- **Actual live duplicates:**
  [live-duplicates-6ff05126-d32d-4e07-8f3e-c084a4b0b47f.json](evidence/live-duplicates-6ff05126-d32d-4e07-8f3e-c084a4b0b47f.json)
  records in-flight `503` plus `Retry-After` and identical completed replays for
  **both workers**. Before/after trace counts confirm no new model calls/fetches.
- **Actual PostgreSQL 16:**
  [postgresql-2026-11-29.json](evidence/application-checks/postgresql-2026-11-29.json) records
  **32 checks passed** against the isolated Docker database on port 5434:
  Argon2id/JWT authentication, ownership, JSON snapshots, timestamps, history,
  restart recovery, and deletion cascades. Its worker responses are synthetic;
  it made **zero provider calls**.
- **Actual browser:** [browser-trial.json](evidence/application-checks/browser-trial.json)
  and `dashboard.png` / `dashboard-mobile.png` record Chromium login, password
  clearing, history, logout, populated verdicts/excerpts, and a 390-pixel mobile
  viewport without overflow. An injection fixture rendered literally and its
  `javascript:` link was omitted. Five rapid Refresh clicks produced only three
  polling requests in 6.5 seconds while running, and zero after completion; there
  were no page reloads or JavaScript errors. UTC-naive timestamps were checked in
  America/Los_Angeles. The latest active-run check uses the application served
  from `/Users/spyda/FNMS/lab2` with migrated real history.
  The [November 29 active-run recheck](evidence/application-checks/2026-11-29-active/browser-trial.json)
  passed against the newly started application too.
- **Actual deployed Render HTTP:** [render-smoke-redeploy-2.json](evidence/render-smoke-redeploy-2.json)
  records **6/6 checks passed** at
  `https://fnms-lab2-verifier.onrender.com`: public health, auth-before-parsing,
  authenticated bad JSON, blocked destinations, cached replay, and changed-body
  conflict. This requested **zero model/search calls**. It proves deployment
  behavior, not cold-start latency or live model verification.
- **Actual Render idle wakeup:** [render-cold-start.md](evidence/render-cold-start.md)
  records 32.866 seconds for the first request after 983.293 seconds idle and
  0.226 seconds for the immediate cached replay. Both fit the 96-second caller
  allowance, with zero usage. A changed-body request accepted after idle proves
  the former registry entry was lost; timing provides wakeup evidence, with
  platform logs needed to conclusively distinguish spin-down from another restart.
- **Controlled failures over real HTTP/TCP:**
  [offline-network-failures.json](evidence/offline-network-failures.json) tests
  both worker-down outcomes using real failed TCP requests and replayed research
  data. It preserves requested K=5, marks missing verification `unverified`, marks
  reused history `stale`, and charges unknown usage once. It contacts no live
  workers and adds no provider spend. `tests/test_common_socket.py` separately
  tests a lost reply using a real local socket and a controlled worker handler.

## The fourteen requirements

| # | Requirement | Implementation and verification |
|---|---|---|
| 1 | Write the orchestration yourself | `orchestrator/engine.py` implements fixed research → project claims → verify → persist routing. `researcher/agent.py` and `verifier/agent.py` implement bounded loops without an agent framework. Researcher tests exercise model-selected search/fetch/remember/finish; orchestrator tests cover routing and merging. |
| 2 | Three services, one network | Separate Uvicorn processes expose the app on port 8010, researcher on 8011, and local verifier on 8012; `VERIFIER_URL` selects Render. `orchestrator/client.py` uses HTTP. Workers do not import another service's implementation or receive DB credentials; shared `common` code is neutral infrastructure. Launcher tests, actual HTTP trials, and live three-service traces verify the boundaries. Only the copied A1 application's orchestrator persists state; original Lab 1A/Lab 1B databases remain untouched. |
| 3 | The contract | `common/schemas.py` defines UUIDs, allowances, strict payloads/results, usage, status, and errors. `common/worker.py` implements public health and required codes: 200 complete/partial, 400 bad body, 401 bad auth, 409 conflicting ID, 500 terminal failure, and 503 temporary/busy with `Retry-After`. Both-worker contract tests and actual HTTP trials cover the contract; provider 500/503 cases also have controlled tests. |
| 4 | Service authentication | Separate researcher/verifier tokens are checked before JSON parsing; wrong/missing tokens return 401. Health is public. Each worker receives only its own service token. Actual local and deployed Render HTTP checks verify authentication, while `tests/test_scripts.py` checks environment isolation. |
| 5 | Validate both directions | Workers reject bad JSON/schema. `orchestrator/client.py` checks correlation IDs, exact result keys, usage bounds, uniqueness, complete coverage, and verdict IDs belonging to sent claims. Invalid content becomes a worker failure without reaching the report. `tests/test_orchestrator.py` covers unknown IDs, malformed results/503s, missing usage, oversized replies, and invalid complete top-K results. |
| 6 | Deadlines and partial results | Worker admission starts the original deadline; finished findings/verdicts survive exhaustion. Current allowances are researcher 900s/caller 990s and verifier 360s/caller 450s, with a 2000s run limit. Tiny-deadline HTTP checks and unit tests verify partials. Live run 2 preserved two developments after research exhaustion and independently verified three claims. Controlled TCP outages verify unverified/stale fallbacks and named failures. The actual Render idle probe passed in 32.866s, within its 96s caller allowance. |
| 7 | Retries and duplicates | The caller freezes the full body/UUID, caps attempts at three, applies exponential backoff, and honors `Retry-After`; 400/401/409/500 are never retried. Workers compare canonical parsed JSON, replay completed results, and return busy 503 without a second job. Both live workers passed in-flight/replay checks with unchanged outbound-call counts. Socket tests cover lost replies. `ORCHESTRATION.md` explains cache loss after restart; this is process-lifetime idempotence, not durable exactly-once execution. |
| 8 | One budget per run | `config.yaml` sets total and componentwise worker shares. `Context` enforces model attempts, page hops including redirects, and tokens. The caller charges each logical UUID once; a missing trustworthy answer retains its full reservation. Tests verify pre-network checks, token reconciliation, redirect accounting, replay accounting, and invalid allocations. Live reports export the allocation/reported/charged ledger; outage fixtures verify unknown-usage charging. |
| 9 | Verdicts checked by code | `verifier/evidence.py` applies HTML entity decoding → Unicode NFKC → whitespace collapse → lowercase. Evidence must be nonempty, at most 300 characters, and a normalized substring of the independently fetched page. V2 asks the model to select an internal quote ID, resolves it to the unchanged excerpt, then validates membership and a narrow exact-event-date prerequisite. Invalid supported evidence becomes unsupported; other verdicts have null evidence. Tests cover fabricated/empty/long quotations, unknown IDs, missing dates, relative-date updates, and date/title-only excerpts. The external response still contains ordinary text evidence. Earlier run 2 contains two supported excerpts and one unsupported claim. Versioned V1/V2 comparisons and the successful V2.1 date-case recheck are recorded below. |
| 10 | Fetch guardrails | `common/runtime.py` limits schemes/time/size/redirects, resolves and checks IPs, pins connections to checked destinations, and rechecks every redirect. Tests cover private DNS, DNS pinning, redirects, limits, IPv6, and metadata. Actual local and Render requests returned unreachable for blocked URLs with zero page fetches/model calls. |
| 11 | Untrusted text crosses agents | `orchestrator/engine.py` sends only `claim_id`, `text`, and `source_url` to the verifier. It sends no researcher summaries, reasoning, or fetched pages. The verifier fetches independently with fresh model messages; routing/budgets remain Python configuration. Tests establish independent fetches, request-local caching, injection boundaries, and unknown-ID rejection; browser checks verify literal DOM rendering. Semantic entailment still requires the manual audit. |
| 12 | Display in the A1 app | The copied A1 authentication/UI displays immutable run snapshots, verdict labels, supported excerpts, source links, complete/partial status, failed workers, stale labels, usage, and duration. It renders web/model content using `textContent` and permits only HTTP(S) links. Actual browser tests verify populated results, history, mobile layout, auth, and polling. PostgreSQL checks verify persistence and ownership. |
| 13 | Trace log | `common/tracing.py` and `orchestrator/trace.py` emit all required fields: ts, service, run_id, request_id, step, direction, endpoint_or_tool, status, latency_ms, attempt, tokens. Latency is measured by callers. The exported run 2 manifest lists all three correlated logs with none missing. Tests cover malformed/oversized/interrupted paths. Logs record counters and safe failure codes rather than credentials or raw provider error bodies. |
| 14 | Secrets | `.env.example` lists credentials; `.env` is ignored. Setup creates distinct secrets and can import only prior provider keys. Role-specific environment whitelists keep DB/JWT/researcher/search secrets out of the verifier and the verifier token out of the researcher. `tests/test_scripts.py` checks isolation and safe process ownership. Render secrets live in environment settings. Live provider calls require the configured approval gate. |

## The PDF's seven self-tests

All worker-general rows were tested against **both** local workers. The blocked
claim-URL row belongs to `/verify`: `/research` accepts topic/K, not claims, and
rejects a claim-shaped payload instead of accepting another endpoint's contract.

| PDF request | Expected answer | Observed evidence |
|---|---|---|
| Missing or wrong token | 401 | Both local workers in `http.json`; Render also passed auth-before-body-parsing. |
| Body fails schema | 400 | Both local workers: authenticated malformed JSON and invalid schema. Render authenticated malformed JSON also returned 400. |
| Same ID and body twice | Same response; no new model calls/fetches | Both workers' live duplicate records show identical hashes and unchanged outbound counts. Local zero-spend replay and Render reordered-JSON replay also passed. |
| Same ID, different body | 409 | Both local workers in `http.json`; valid changed-body conflict also passed on Render. |
| Same ID while first is processing | 503 plus `Retry-After`; no second job | Both workers' live in-flight duplicates passed. A socket test additionally covers a caller losing the first reply. |
| Metadata or localhost claim URL | unreachable, no fetch attempted | Local verifier and Render returned unreachable with zero model/fetch/token usage. IPv6/private/link-local/unspecified destinations were also checked. |
| Tiny time budget | partial with completed work | Both local workers returned HTTP 200 partial in actual HTTP tests. Controlled tests additionally prove finished findings/verdicts survive exhaustion. |

## Empirical submission work and remaining gates

1. **Prior tracker readiness:** [lab1b-readiness.md](evidence/lab1b-readiness.md)
   records 44 passing tests, lint, CLI startup, and dependency consistency from a
   fresh sparse Git checkout with a new virtual environment and freshly installed
   pinned dependencies. Secrets and saved state were excluded; all original
   files checked remained unchanged. It also records a historical complete
   top-five baseline. The readiness check made no new live Lab 1B requests.
2. **Real Lab 2 research:**
   [run 1](evidence/72b388a4-8d9b-45a9-8e8b-ee2de80d42cb/report.json) honestly ended
   partial with no developments.
   [run 2](evidence/6ff05126-d32d-4e07-8f3e-c084a4b0b47f/report.json) honestly ended
   partial with two developments/three claims: two supported, one unsupported,
   none unreachable. Its [manifest](evidence/6ff05126-d32d-4e07-8f3e-c084a4b0b47f/manifest.json)
   includes all three logs. Run 3 `c91e5bbc-5372-48e6-9dc3-b40e56a27e81` ended
   partial with four developments/four unverified claims: research exhausted
   its step budget and the verifier rejected an invalid model response.
   The populated UI showed both failures, stopped polling, and re-enabled its
   run button. No historical result was rewritten to hide those failures.
   Run 4 `99850bfa-e440-4638-8168-6658f7901c51` saved three findings but failed
   on repeated provider tool-validation errors, producing an explicitly stale
   fallback. The finish call now submits only validated finding IDs. A new
   default-K=5 trial, [run 5](evidence/5ccbeeab-a708-4ab6-8977-489efaf4e368/report.json),
   completed successfully through Render in 1125.166 seconds, with five findings,
   two supported claims, and three unsupported claims. Its
   [manifest](evidence/5ccbeeab-a708-4ab6-8977-489efaf4e368/manifest.json) contains
   all three services. The Render export's capture cutoff is stated in
   [its provenance record](evidence/render-run5-export-provenance.json); it covers
   all provider/page calls and a completed replay, while later caller retries
   are recorded in the orchestrator trace. The actual rate-limit and transport
   recovery used the same UUIDs and charged each worker once.
   [Run 6](evidence/39ca6bfb-7568-4a94-90a0-0a74c9c74b0e/report.json) preserved
   three fresh findings after the research step limit, but the verifier's
   `provider_bad_response` failure left all three unverified. Its trace indicates
   a rejected provider HTTP response, without retaining its exact status/body.
   Its three-service trace bundle
   preserves the HTTP 500 and conservative usage accounting. The verifier's
   existing bounded correction now covers that response failure as well, and
   the redeployed version passed the six HTTP smoke checks before trial 7.
   [Run 7](evidence/d7e6a1f8-606b-44d1-abc9-c0d0da0f8b3e/report.json) preserved
   four findings at the research step limit and completed verification: two
   supported, two unsupported, none unreachable. It took 916.743 seconds.
   [Terminal UI and snapshot checks](evidence/application-checks/2026-11-29-trial7/terminal-ui-api.json)
   passed, including stopped polling and a re-enabled run button. Direct database,
   API, JSON and Markdown contents agree, and prior reports remain unchanged.
   [Run 8](evidence/f31c23b4-dcf5-4a9a-9cfb-c51bd54bc5a8/report.json) preserved
   five findings but exhausted its budget before an accepted `finish`. Verification
   completed with two supported, two unsupported, and one unreachable claim in
   948.787 seconds. [UI/API checks](evidence/application-checks/2026-11-29-trial8.json)
   confirmed all labels, excerpts, links, and the researcher-only failure.
   Its five IDs cover three model families, with overlapping contributions;
   it is not evidence of five substantively distinct model developments.
   [Run 9](evidence/93c34902-b3ef-4fb4-964b-46db4075dbf5/report.json) completed
   K=3 with an accepted model-selected `finish`, two supported Octo checkpoint
   variants and one unsupported pi0 checkpoint claim. There were no failed
   workers. It took 433.351 seconds and charged 12 model steps, four page requests,
   and 30,058 tokens. Its
   [terminal browser check](evidence/application-checks/2026-11-29-trial9/terminal-ui-api.json)
   and direct database/file checks passed. The earlier eight reports are unchanged.
   Runs 7 and 9 now include their actual Render verifier exports. They match
   the saved ledgers exactly: run 7 has four model calls, six page requests and
   14,023 tokens; run 9 has three model calls, two page requests and 5,768 tokens.
   Both manifests contain all three services with no missing logs. Only the
   supplemental run-8 remote log remains missing. Existing complete three-service
   bundles also remain available for runs 2 and 5.
   [Run 10](evidence/fe333453-5883-419b-8c05-1cb8df5ef615/report.json) then accepted
   the researcher's K=3 finish after 15 steps, but its first verifier model call
   failed with `provider_daily_quota`. All three findings remain unverified; total
   charged usage is 16 model steps, eight fetches, and 47,202 tokens. Its
   [source review](evidence/source-review-run10.md) records an unresolved Octo
   release-year/version distinction and possible overlap between two findings.
   There are zero completed verdicts to score for that trial. The report remains
   unchanged and is separate from the frozen nine-trial audit. Application trial
   11 has no completed result recorded here yet.
3. **Render cold start:** the November 25 measured idle probe passed; its
   request/response evidence and caller trace are committed alongside the new
   November 29 deployment smoke check. The diagnostic is clearly marked as
   zero-spend blocked-address work, not a robotics research result.
4. **Claim source review:** [The completed audit](evidence/claim-audit.json) contains
   all nine unsupported and ten supported instances selected with seed 42. The eligible
   supported population is exactly ten, so all ten appear in shuffled order. Stale
   copies, unreachable claims, and unverified claims are excluded from the nineteen-row
   list.
   [The claim-by-claim review](evidence/claim-review-guide.md) records the
   source-support judgment, rationale, access details, and qualifications for every row.
   **9 original verdicts agree, 7 disagree, and 3 remain unresolved** against the
   inspected citations. The disagreements include one supported claim without full
   citation support and six apparent false negatives. Null correctness values explicitly
   mean reviewed but unresolved. Original report claims, quotations, and verdicts remain
   unchanged.
   [The source-review record](evidence/claim-source-review-2026-11-29.json) preserves
   access differences and primary corroboration. Historical worker-fetched context and
   negative-verdict reasons are unavailable, so current-source disagreements do not
   establish same-context model error rates. `ORCHESTRATION.md` includes the
   nineteen-row summary and assessment of cost, latency, and verification value.
   The audit helper counts an identical source/export copy only once per run and claim
   ID; conflicting copies are rejected. A stable claim ID in two genuine runs remains
   two observations. Generate a new checklist with a different output filename to
   preserve this review.
5. **Grading readiness:** keep the isolated A1-derived PostgreSQL database awake,
   configure matching Render/local credentials, and follow README setup/start
   instructions. Only free-tier use was authorized. If a paid account is added,
   configure the prompt's provider-side hard spend cap before requests;
   application token limits do not establish a billing-console cap.

The required contract explanation, cross-service latency table, duplicate code
excerpts, restart limitations, injection discussion, and measured comparison
belong in [ORCHESTRATION.md](ORCHESTRATION.md). This ledger does not replace that
document or label pending evidence as completed work.

## Correction prompted by live run 3

The verifier requests strict JSON-schema output using the schema generated
from `ModelVerdict`; every field is required and extra properties are forbidden.
V2 constrains its internal evidence field to the supplied quote IDs or null;
Python returns the selected source excerpt in the unchanged external schema.
This uses the provider's documented structured-output support for the configured
GPT-OSS models ([Groq documentation](https://console.groq.com/docs/structured-outputs)).
Python still checks exact claim IDs and independently validates evidence.

The first verdict call permits 1024 output tokens and one optional correction
permits 1536, both capped by the same runtime configuration and original worker
budget/deadline. The correction uses a literal trusted instruction and the same
claim/page data; rejected output is never copied into messages or logs. It occurs
for invalid verdict output, invalid supported quotations, invalid exact-date evidence, or
`provider_bad_response`, which covers rejected provider HTTP responses and malformed
response envelopes. Authentication and other provider failures keep their behavior.
A known-invalid quotation retains its unsupported fallback if the correction is
invalid or cannot fit the budget. Without that validated fallback, a second
malformed verdict remains terminal. Tests using the real budget boundary
prove both attempts are charged, insufficient allowance prevents the correction
call, and completed prior verdicts survive budget/deadline exhaustion. Worker HTTP
response validation and terminal-code retry policy remain unchanged. This source
strict-schema fix completed five real verdicts in trial 5. Trial 6 exposed a
rejected provider HTTP response; the same single correction allowance now
covers that failure code too. Tests verify recovery, repeated terminal failure, original
budget enforcement, and that mixed error types never receive a third attempt.

The November 29 source-review follow-up also replaces prefix-only truncation with
bounded, ordered source passages in `verifier/context.py`. Tests cover late-page
evidence, separated claim components, nearby negation, exact source slices,
omission markers, and the unchanged 14,000-source-character ceiling. V2 shares
that ceiling between context and at most eight exact excerpts from
`verifier/quotes.py`; model-selected IDs prevent transcription changes to
punctuation or inline-node whitespace. The revised prompt
explicitly checks date meaning, uncertainty, numeric precision, and named
checkpoint availability. These tests establish selection and repair mechanics;
live results are recorded separately below.

## V1 diagnostic and V2 validation status

The [completed V1 diagnostic](evidence/verifier-comparison-2026-11-29-20b.json)
compares the baseline against the first prompt/context/repair revision using
free-tier `openai/gpt-oss-20b`. Both versions saw the same fetched page text for
each of nine selected claims, with expected judgments excluded from model input.
All nine comparisons completed: **5/9 baseline judgments and 6/9 V1 judgments
matched the source review**, with one improvement and zero regressions in this
sample. GR00T N1.5 changed to supported, while the exact OFT date false positive
and REST-serving/pi0 checkpoint false negatives persisted. Baseline usage was
10 model attempts and 38,646 charged tokens; V1 used 11 and 47,374. Source-fetch
requests are recorded separately. The diagnostic made no search calls or database
writes and is not a new application report or Render HTTP test. These cases
guided the changes and are not a held-out accuracy estimate. The historical
nineteen-row audit and reports remain unchanged.

V2 additionally selects quote IDs and validates narrow exact-date prerequisites
in `verifier/precision.py`. It derives required ISO dates from the original claim,
accepts equivalent full calendar-date spellings, and requires event wording in
the selected excerpt. A dated update saying an event was recently or previously
released is insufficient without an explicit event-date statement. The same
normalization handles HTML entities, Unicode forms, and inline-node line breaks;
omitting the date or choosing a bare date/title fragment cannot evade validation.
This guard does not resolve subjects or establish general semantic entailment.

`common/runtime.py` preserves bounded HTTP(S) anchor destinations during HTML
extraction, including resolution against the first document base after validation.
An invalid or credential-bearing first base suppresses relative expansion;
absolute permitted links remain available. Links are source data and are never
fetched merely because they were extracted. The original scheme, credential,
DNS, redirect, size, deadline, and usage checks remain in force.

The final suite passes **359 tests**, including 60 precision cases and a verifier
integration regression for a date-first claim with a later conjunction. Ruff
passes. The [V2.1 regression record](evidence/application-checks/verifier-v2-1-regression-2026-11-29.json)
also links the 11 actual local HTTP checks performed on V2; the V2.1 correction
changes only internal date parsing and its tests.

The [V2 live comparison](evidence/verifier-comparison-v2-2026-11-29-20b.json)
returned **2/3 correct for each arm**, with REST improving and the exact date
regressing. Its changed HTML extraction was shared by both arms. All source
hashes differ from V1, so those trials do not isolate prompt effects across time.
The [V2.1 date recheck](evidence/verifier-v2-1-date-recheck-2026-11-29.json)
correctly rejected the same frozen date-case source after two model attempts,
using 10,407 tokens. That is a separate one-case result, not an updated 3/3 score.
Historical failures remain preserved. Trial 11 is documented separately below;
final Render deployment checks remain pending. None of these diagnostics is a
held-out accuracy estimate.

## Research-tool and launcher corrections

Live tool rejections led to a smaller internal action schema. `finish` now ranks
already validated development IDs, and `remember_development` takes four strings
(ID, title, one factual claim, URL). Python constructs the summary, one-claim list,
and deterministic claim ID; the worker HTTP response contract is unchanged.
The researcher asks for one factual property per claim and substantive model
developments. GPT-OSS research calls disable parallel tools and request low
reasoning effort, following the provider's documented capabilities. Rejected
calls remain charged and historical results are preserved.

The immediate-restart test exposed a launcher mismatch: a plain port probe could
reject a socket in TIME_WAIT even though Uvicorn could reuse it. The probe now
uses SO_REUSEADDR, matching Uvicorn. Real socket regressions show that a current
listener is still rejected and a recently closed listener can be restarted.
The regression failed with the original probe. See
[restart-regression.md](evidence/application-checks/restart-regression.md).


## Final application trial and remaining live gates

[Trial 11](evidence/32f8129f-26dc-4e53-9e37-974862fdbba3/report.json) exercised the
actual UI start, authentication, orchestration, persistence, stale fallback, and
terminal display using V2.1 with temporary 20B/local-verifier settings. The
researcher hit its daily quota on attempt six; it returned a terminal failure
before an accepted finish. The verifier was not dispatched. The three displayed
claims are unchanged stale copies from trial 10, not three new research results.

The [terminal browser checks](evidence/application-checks/2026-11-29-trial11/terminal.json)
pass all 17 comparisons, and [database/API/report checks](evidence/application-checks/2026-11-29-trial11/persistence-final.json)
confirm consistent content, unchanged earlier reports, correct ledger totals,
stopped polling, and a re-enabled run button. Six model attempts, two fetches,
and 24,752 tokens were charged once; elapsed time was 225.227 seconds. The
[claim review](evidence/source-review-run11.md) has zero fresh claims and no
verifier-accuracy denominator. The absent verifier log means it was not invoked.

The application has eleven preserved genuine trials (two complete, nine partial)
across development versions. The final verifier has targeted live diagnostic
successes but **no successful full application run on its final version yet**:
120B quota stopped trial 10's verifier; 20B quota stopped trial 11's researcher.
Further live calls stopped, and the saved 120B/Render configuration is restored.
The updated Render deployment and a complete post-fix live application run after
quota recovery are the remaining gates. These limits prevent certifying a 100%
grade or labeling all empirical requirements as passed on the final deployment.


## Render deployment identity recheck

After deployment was reported Live, all six [non-spending Render HTTP checks](evidence/application-checks/render-post-push-2026-11-29.json) passed, with zero model/search
requests. Render's displayed commit was reported as `6faadc5`. Read-only GitHub
checks independently find that same `pyda_wip2` commit, with the new context,
quotation, and precision modules absent. They remain untracked locally, while
the existing verifier agent/runtime files have uncommitted changes. The
[provenance record](evidence/application-checks/render-deployment-provenance-2026-11-29.json)
therefore confirms the older deployment's contract behavior. Deployment of V2.1
and a successful full application run after quota recovery remain pending.
