# Observed Render idle wakeup

The actual submitted `orchestrator.client.call_worker` contacted the deployed
verifier after **983.293 seconds of uninterrupted idle time** (16 minutes,
23 seconds). No model or search provider call was requested.

| Observation | HTTP status | HTTP trace latency | Full caller elapsed time |
| --- | --- | --- | --- |
| First request after idle | 200 | 32.830350 seconds | 32.866169 seconds |
| Immediate identical replay | 200 | 0.209945 seconds | 0.225544 seconds |

The full caller difference was **32.640625 seconds**. Both requests completed
on their first attempt within the **96-second caller allowance**: a 6-second
worker budget plus 90 seconds for connection and cold-start overhead. Both
responses reported zero steps, zero fetches, and zero tokens; the orchestrator
charged zero usage as well. Their response bodies were identical.

This also tests loss of the in-memory registry. The smoke request originally
used a 5-second worker budget. During that warm smoke test, a changed body using
the same request ID returned 409. After the idle window, the probe reused the
same request and run IDs but changed only the budget to 6 seconds. It returned
200, showing that the original registry entry was no longer present. The
immediate identical replay then returned the new cached response.

Cache loss together with a slow first response and fast replay provides observed
evidence of process loss and wakeup. Attribution specifically to Render's idle
spin-down also depends on the recorded absence of intervening deployments or
other restarts; it is not inferred from elapsed idle time alone.

- First request began: `2026-11-25T08:43:34.139796Z`.
- Final warm response completed: `2026-11-25T08:44:07.231213Z`.
- Full request metadata and results: `render-cold-start.json`.
- Actual caller JSONL: `cold-start-trace/orchestrator.jsonl`.

These are explicitly labeled blocked-address diagnostic fixtures, not robotics
research results. A future cold probe needs a fresh smoke record; this particular
smoke ID now belongs to the probe's 6-second request.
