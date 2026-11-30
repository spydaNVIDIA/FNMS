# Lab 2 — Agentic orchestration

Three small services extend the A1 authenticated app and the Lab 1B robotics tracker.
The orchestrator calls a real researcher and an independent verifier over HTTP.
Only the orchestrator has database access. Lab 1A and Lab 1B are separate submissions
and are not modified by these scripts.

The assignment says to persist history in the A1 database. To honor the request to
leave both earlier labs untouched, this copy retains A1's authentication/user
schema and adds `orchestration_runs` in an isolated database. It does not write to
the earlier labs' databases. The database URL can be changed if grading requires
a specific hosted instance; only the orchestrator receives that setting.

## Quick start

Prerequisites: Python 3.11+ and Docker Desktop. From this directory:

```bash
./scripts/setup.sh
# Edit .env: set MODEL_API_KEY and TAVILY_API_KEY.
# For free-tier-only accounts, or AFTER setting hard paid-provider spending caps:
# set LIVE_CALLS_APPROVED=true.
./scripts/start.sh
./scripts/status.sh
```

Open **http://localhost:8010**. Login with the seeded local account:
`NYUgrader` / `Courant2026!`, or create an account. The UI and API share one origin.
Click **Run research and verification**. This makes live provider calls; startup,
page visits, and refreshes do not. Runs are deliberately sequential and paced to
respect free-tier rate limits, so a run can take several minutes.

To trigger the same workflow from a terminal:

```bash
./scripts/run.sh
```

To stop only the processes owned by this Lab 2 launcher:

```bash
./scripts/stop.sh
```

The database volume is preserved. Ports are 8010 (orchestrator/UI), 8011
(researcher), 8012 (local verifier), and 5434 (isolated PostgreSQL). Existing labs'
ports and database containers are not touched. A local SQLite URL can be used for
isolated offline tests; the normal launcher uses the copied A1 schema in Postgres.
Shutdown gives in-flight requests five seconds to finish. On the next startup,
any interrupted run is marked partial with an explicit restart reason.
The prompt's “A1 database” is implemented as the database of this copied A1 app;
it holds both users and Lab 2 runs. The original submissions' databases are not shared.

Setup can reuse ONLY provider credentials from an existing ignored environment file:

```bash
./scripts/setup.sh --reuse-provider-env ../lab1b/.env --approve-free-tier
```

Use `--approve-free-tier` only for free-tier accounts with no paid usage. The script
never prints secrets. It creates distinct random worker tokens and a JWT secret.

## Code map

| Directory | Responsibility |
| --- | --- |
| `orchestrator/` | A1 auth, HTTP routing/retries, run budget ledger, immutable DB snapshots, UI API |
| `researcher/` | Hand-written search/fetch/remember/finish loop; no database access |
| `verifier/` | Independent fetch and per-claim semantic check; evidence normalization in code |
| `common/schemas.py` | Strict request/response wire contract |
| `common/worker.py` | Auth before JSON parsing; in-flight/cached/conflicting request state machine |
| `common/runtime.py` | Request-local deadlines, model-call/token/page-hop accounting, provider and fetch I/O |
| `frontend/` | Small same-origin dashboard; web content rendered with textContent |
| `scripts/` | Setup, owned-process lifecycle, CLI runs, evidence export and audit preparation |
| `tests/` | Offline unit/integration tests and actual-HTTP contract trials |

Shared code is neutral transport/schema/I/O infrastructure. No service imports or
directly calls another service's application/agent implementation. The verifier
does not receive researcher summaries, reasoning, fetched text, or saved state.

## The flow

1. Authenticate the user, load the most recent non-stale ranking, allocate fixed shares.
2. Send one logical `/research` request. The real model chooses research tools.
3. Project its claims into only `claim_id`, `text`, and `source_url`.
4. Send one logical `/verify` request. Independently fetch sources, then check claims.
5. Validate the workers' responses, including IDs, coverage, evidence fields and usage.
6. Combine findings/verdicts and persist a complete or partial immutable snapshot.

The researcher requires K distinct developments at successful finish. A fetch count
does not determine readiness. `remember_development` preserves useful partial work.
Once K findings are saved, the model calls `finish` with their IDs in ranked order;
Python checks those IDs and their fetched-source provenance before accepting them.
The internal save tool takes four strings: ID, title, one factual claim, and URL.
Python builds the summary and stable claim ID. This keeps the model responsible
for research decisions while avoiding repeated, nested report serialization.
The verifier may reuse a page within one request, but never a researcher page or a
cross-run source cache. Unsupported claims remain visible, clearly labeled.

## Contract and failure semantics

Both workers expose public `GET /healthz`. Work endpoints require separate Bearer
tokens: `POST /research` uses RESEARCHER_TOKEN, `/verify` uses VERIFIER_TOKEN.

The request is exactly the assignment envelope:

```json
{
  "request_id": "<UUID per logical request>",
  "run_id": "<UUID shared by a run>",
  "time_budget_ms": 60000,
  "budget": {"max_steps": 10, "max_fetches": 8, "max_tokens": 40000},
  "payload": {"topic": "open-source robotics foundation models", "k": 5}
}
```

`/verify` replaces payload with `{"claims":[{"claim_id":"...","text":"...","source_url":"..."}]}`.
The prompt leaves the complete response envelope unspecified. Our documented
extension includes `request_id`, `run_id`, `status`, `usage` (`steps`, `fetches`,
`tokens`), `result`, and nullable `error` (`code`, `message`, `retryable`).

| HTTP | Meaning | Orchestrator retry |
| --- | --- | --- |
| 200 | Complete or partial result | No |
| 400 | Malformed JSON or schema | No |
| 401 | Missing/wrong service token, even with a malformed body | No |
| 409 | Same request ID, different parsed JSON | No |
| 500 | Terminal worker failure | No |
| 503 | Work in progress or temporary provider unavailability; Retry-After included | Bounded retry |

Retries reuse identical serialized bodies, IDs, and time_budget_ms. A worker keeps
one managed job per ID. In-flight duplicates get 503; finished duplicates receive
the original response without new model calls or fetches. One Uvicorn process per
service is intentional: the in-memory registry is not shared across processes.
A worker restart clears it; this does not provide durable exactly-once execution.

Verifier failure means **unverified**, never unsupported. A blocked/unfetchable URL
means **unreachable**. Researcher failure carries the prior ranking forward as
**stale** and explicitly says there are no new results. Empty history yields an
honest empty partial report. Partial fresh research remains usable.

## Budgets, deadlines, and source safety

`config.yaml` defines total and fixed worker shares. Each model attempt is a step;
each outgoing page request, including redirects, is a fetch. Workers enforce the
shares and combined token usage. Token reservations include tools and bounded output;
unknown failed-call usage stays charged conservatively. These estimates are not an
account billing meter. Search attempts have a separate small local ceiling.

The orchestrator charges each UUID once. Missing or malformed responses retain the
full allocation. Uncertain spend is never reallocated to another worker. Runtime
deadlines use monotonic elapsed time; caller timeouts include additional cold-start
allowance. Provider waiting stays inside the original worker deadline.

Fetches require HTTP(S), reject credentials and nonpublic resolved IPv4/IPv6
addresses, pin connections to checked IPs while preserving hostname/TLS validation,
and check/count every redirect. Reads are bounded by size and remaining time.

Supported evidence must be nonempty and <=300 characters. Code decodes HTML
entities, applies Unicode NFKC, collapses whitespace, lowercases, and checks substring
presence in independently fetched text. This proves quotation presence, not semantic
entailment; the source review evaluates the latter.

For long pages, `verifier/context.py` selects claim-relevant passages, keeps nearby
qualifications and original source order, and marks omitted text. The V2 verifier
also builds at most eight exact excerpts in `verifier/quotes.py`. The model selects
a quote ID; Python resolves it to the unchanged source excerpt before returning
the ordinary verdict/evidence response. IDs are internal to the model call, and
unknown IDs fail validation. The selected context and excerpt catalogue together
remain capped at 14,000 source characters. The prompt checks every material clause,
uncertainty, numeric bounds, and explicit checkpoint-loading documentation.

`verifier/precision.py` adds a narrow date prerequisite for clear ISO-dated release,
launch, or publication claims. The selected excerpt must include the equivalent
calendar date and event wording. A dated update saying an event happened recently
or previously does not establish its exact day. Checks use the same normalization,
including text split across HTML inline nodes; removing the date or selecting only
a date/title fragment cannot evade them. This is not a general entailment checker.

HTML extraction preserves bounded HTTP(S) link destinations as source text, so
a checkpoint URL is not lost behind a generic link label. Relative URLs honor the
first document base after validation; an invalid first base suppresses relative expansion.
Credentials are excluded, and reading a link never fetches its target.

Invalid schema, provider-response, quote selection, or date evidence can use one
shared correction after the initial model attempt. Every provider attempt,
including transient retries, uses the original request budget. A rejected excerpt
stays unsupported if its correction cannot fit or still fails validation; provider
failures still propagate. Fixed `verify_claim` trace codes distinguish these cases
without logging source or model text. Versioned live diagnostic results appear below.

## Deploy the verifier to Render

Render hosts code on an internet-accessible server. Only the verifier goes there;
the authenticated dashboard, researcher, and database stay on your computer.
Create an account at https://render.com using GitHub, then open its dashboard.

1. Make this lab2 directory available in your GitHub repository. Keep `.env` excluded.
2. In Render choose **New Web Service**, connect that repo, and choose the **Free** plan.
   This repository is `spydaNVIDIA/FNMS`; select the branch containing the new folder
   (`pyda_wip2` during implementation). Choose the Python 3 runtime.
3. Set root directory to `lab2`.
4. Build command: `pip install -r requirements.txt`.
5. Start command: `uvicorn verifier.app:app --host 0.0.0.0 --port $PORT --workers 1`.
6. Health-check path: `/healthz`.
7. Add environment variables `VERIFIER_TOKEN` (same value as local .env),
   `MODEL_API_KEY`, `MODEL_BASE_URL`, `MODEL_NAME`, `MODEL_MIN_INTERVAL_SECONDS`,
   and `LIVE_CALLS_APPROVED=true` after confirming free-tier/spending-cap settings.
   Do not configure DATABASE_URL, JWT_SECRET, RESEARCHER_TOKEN, or TAVILY_API_KEY there.
8. Locally set `VERIFIER_URL=https://<your-service>.onrender.com`, then stop/start.
   The launcher will omit the local verifier and use the remote URL.

Copy each secret's value after `=` from local `lab2/.env`, without surrounding
quotes. The nonsecret environment values are:

| Name | Value |
|---|---|
| `MODEL_BASE_URL` | `https://api.groq.com/openai/v1` |
| `MODEL_NAME` | `openai/gpt-oss-120b` |
| `MODEL_MIN_INTERVAL_SECONDS` | `35` |
| `LIVE_CALLS_APPROVED` | `true` for the confirmed free-tier accounts |
| `PYTHON_VERSION` | `3.11.11` |
| `LOG_DIR` | `/tmp/lab2-traces` |

Click **Deploy Web Service** and wait for **Live**. The `https://...onrender.com`
address is your verifier API address. The UI remains at http://localhost:8010.
The provider's [FastAPI deployment guide](https://render.com/docs/deploy-fastapi)
and [environment settings guide](https://render.com/docs/configure-environment-variables)
explain the dashboard fields.

If the new folder is not in GitHub yet, run these from the FNMS repository root
and select that branch in Render:

```bash
git add lab2
git commit -m "Add Lab 2 agentic orchestration"
git push
```

`render.yaml` also describes the verifier deployment. Rendering stays in the local
authenticated UI. Render's service logs contain JSONL traces on stdout; export the
relevant verifier entries before log retention expires. Local disk and idempotency
cache do not survive Render restarts/spin-down.

To collect a remote run's trace, open the verifier service's **Logs** page, choose
a time range containing the run, and search for its run UUID. On macOS,
**Command+Shift+C** copies the displayed logs ([Render log controls](https://render.com/docs/logging)).
Save the application JSON objects as one object per line, without dashboard
prefixes, then pass that file to the exporter:

```bash
./scripts/export.sh --run-id <RUN_UUID> --verifier-log /path/to/verifier.jsonl
```

Use a new `--output` directory if that run was already exported. The manifest
explicitly lists missing service logs; it does not substitute local verifier logs
for work that ran on Render.

To measure a real cold start, let the deployed verifier idle for >15 minutes without
health polling, then run again. Compare caller latency against worker processing
latency using the same request ID; record the result rather than substituting a
simulated delay. The local database must remain available during grading.

## Verification and evidence

```bash
.venv/bin/python -m pytest -q
.venv/bin/python -m ruff check .
# With all services running; uses no live model/search calls:
.venv/bin/python -m tests.trials
./scripts/export.sh
./scripts/evaluate.sh --output evidence/claim-audit-new.json
```

Tests use explicitly marked fixtures. They are not submitted as live research.
Runtime reports/traces live under `.state/`; export creates an evidence bundle for
intentional submission. Every service trace includes the prompt's eleven fields;
`tokens` is a numeric usage count, never an authentication token.

See `REQUIREMENTS.md` for coverage and `ORCHESTRATION.md` for design reasoning and
measured results. The original nine retained live runs supply the frozen claim sample.
The audit helper selects every unsupported claim and ten supported instances; the completed source
review is saved separately from the original reports. Generate new checklists under a
new filename to preserve those judgments. No Lab 2 day-apart naming rule is imposed.

Before the verifier revisions below, the November 29 recheck passed 225 offline
tests, Ruff, 32 PostgreSQL checks,
11 actual HTTP checks using the deployed verifier, and Chromium checks for active
run polling, authentication, history, safe text rendering, and mobile layout.
The prior tracker also passed 44 tests from a fresh isolated Git checkout and
dependency installation. These checks are separate from the live research and
claim-review evidence; their current status is recorded in `REQUIREMENTS.md`.
The completed remote trial `5ccbeeab-a708-4ab6-8977-489efaf4e368` has five findings
and all three service logs in its `evidence/` bundle. Terminal browser checks also
confirmed that polling stops and the run button re-enables after completion.

The [final November 29 recheck](evidence/application-checks/final-recheck-2026-11-29.json)
repeated all 225 tests and Ruff, 11 actual HTTP checks, and six deployed Render
checks. A fresh browser session passed 40 field comparisons against saved live
trials 5, 7, 8, and 9, with no JavaScript errors, page reloads, or polling after
terminal-history refresh. This recheck made zero model/search calls; it did not
repeat the earlier PostgreSQL suite or create additional live research reports.
Those checks describe commit `6faadc5`, used for live trials 7–9; those comprise
two partial runs and one complete run. They do not certify the later V2 changes
or a new Render deployment.

The original nine genuine trials remain preserved. Their latest complete run,
`93c34902-b3ef-4fb4-964b-46db4075dbf5`, used K=3, completed an explicit `finish`,
and returned two supported claims and one unsupported claim in 433.351 seconds.
Its UI, API, PostgreSQL row and saved files agree. Its
[three-service bundle](evidence/93c34902-b3ef-4fb4-964b-46db4075dbf5/manifest.json)
now includes the actual Render verifier export, whose three model calls, two page
requests and 5,768 tokens match the saved ledger exactly. Run 7's remote export
also reconciles exactly. Only the supplemental run-8 verifier log remains missing.

The frozen nine-trial audit population contains ten supported, nine unsupported,
one unreachable and seven fresh unverified instances. All nineteen selected claims have source-review findings
in [claim-audit.json](evidence/claim-audit.json) and the [claim-by-claim
review](evidence/claim-review-guide.md): **9 original labels agree, 7 disagree, and 3
remain unresolved** against the inspected citations. Unresolved entries contain reasons;
they are not unfinished rows. These counts do not reconstruct historical worker contexts
or establish an overall accuracy rate. The discussion and cost/latency assessment are in
`ORCHESTRATION.md`. This completed review supersedes the pending-review status in the
earlier final-recheck snapshot. To generate a separate checklist without overwriting the
completed review:

```bash
./scripts/evaluate.sh --reports evidence/*/report.json --output evidence/claim-audit-new.json
```

## Verifier follow-up and live diagnostics

[Trial 10](evidence/fe333453-5883-419b-8c05-1cb8df5ef615/report.json) accepted the
researcher's K=3 finish after 15 model steps. The verifier's first model attempt
then hit `provider_daily_quota`, leaving all three claims **unverified** and the
run partial. It contributes no completed semantic verdict to accuracy scoring.
Its [separate source review](evidence/source-review-run10.md) records the Octo
release-year/version ambiguity and overlapping findings; the original report and
nineteen-row audit are unchanged.

The [completed V1 comparison](evidence/verifier-comparison-2026-11-29-20b.json)
used free-tier `openai/gpt-oss-20b` on nine selected, previously reviewed claims.
Both versions received identical fetched page text for each case. The baseline
matched the review in **5/9** cases and V1 in **6/9**, with one improvement and
zero regressions in that sample. The exact OFT release-date false positive
persisted; the REST-serving and pi0 checkpoint claims also remained unsupported.
V1 used 11 model attempts and 47,374 charged tokens, versus 10 and 38,646 for the
baseline. This local verifier diagnostic made no searches or database writes.
The cases informed the fix, so it is not a held-out accuracy estimate, a new
tracker report, or a test of the Render HTTP service.

V2 adds quote IDs, a narrow date guard, and preserved link destinations. Its
[three-case live comparison](evidence/verifier-comparison-v2-2026-11-29-20b.json)
returned 2/3 correct in each arm: one improvement (REST) and one regression (the
exact-date claim). The regression exposed a parser bug, corrected in V2.1. A
[separate live date recheck](evidence/verifier-v2-1-date-recheck-2026-11-29.json)
now returns unsupported against the same frozen source, using two calls and
10,407 tokens. The failed V2 evidence remains preserved; these separate results
are not combined into a new three-case score.

The final code passes **359 offline tests and Ruff**; V2 also passed **11 actual
local HTTP checks**, which made no provider calls. See
[regression evidence](evidence/application-checks/verifier-v2-1-regression-2026-11-29.json).
Both comparisons used reviewed cases that informed the fixes, and are not a
held-out accuracy estimate. V2 source extraction changed for both comparison
arms, so cross-trial differences cannot be assigned to the prompt alone.
Application trial 11 and the remaining deployment gate are described below. The saved model default remains 120B; temporary
free-tier 20B diagnostics were approved after the 120B quota rejection.


[Trial 11](evidence/32f8129f-26dc-4e53-9e37-974862fdbba3/report.json) was started
through the UI exactly once using V2.1 and 20B. It stopped on the researcher's
sixth model request because that model's daily quota was exhausted too. It
correctly displays three stale, unverified prior findings. No verifier call
occurred. All 17 terminal browser comparisons and API/database/file reconciliation
checks passed; earlier reports are unchanged. Duration: 225.227 seconds. Charged
usage: six model attempts, two page requests, and 24,752 tokens.

There are now **eleven preserved application trials: two complete and nine partial**.
These span several development revisions. The two newest application trials
both encountered provider quota limits; neither proves a successful full run on
the final verifier code. **Remaining live gates:** push/deploy the updated verifier
to Render, then repeat a complete application run when provider quota is available.
No further model requests were made after the 20B quota rejection. The application
is restored to its saved 120B model and Render URL; `.env` defaults were not edited.


The post-push Render check passed all six non-spending HTTP checks. The Live
deployment's reported commit is still `6faadc5`, matching GitHub's current
`pyda_wip2` head; it predates the verifier fixes. The new verifier modules remain
uncommitted locally, so this confirms the existing service is healthy, not that
V2.1 is deployed. See the [deployment provenance](evidence/application-checks/render-deployment-provenance-2026-11-29.json)
and [HTTP results](evidence/application-checks/render-post-push-2026-11-29.json).
The updated-code deployment gate remains open.
