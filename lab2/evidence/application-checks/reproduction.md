# Reproducing the application checks

Run these commands from the Lab 2 directory after `./scripts/setup.sh`.

```bash
.venv/bin/python -m pytest -q
.venv/bin/python -m ruff check --no-cache .
./scripts/start.sh
.venv/bin/python -m tests.trials --output evidence/http-recheck.json
```

`tests.trials` checks the actual running orchestrator and both configured worker
URLs. A remote `VERIFIER_URL` in `.env` makes its verifier checks use Render. All
its work requests use zero model tokens and no permitted fetch work; it does not
generate a successful research report.

With the isolated PostgreSQL database running and no active research run:

```bash
.venv/bin/python -m tests.postgresql_trial --output evidence/postgresql-recheck.json
```

This checks the real app, authentication, ownership, persistence, recovery, and
deletion behavior against PostgreSQL. It substitutes explicitly labeled worker
fixtures and removes only the accounts and rows it creates. It refuses a database
with a running job because its restart-recovery test would otherwise interrupt
that job. Earlier Lab 1 databases are outside its permitted targets.

The optional Chromium helper is `tests/browser_trial.cjs`. It requires Node.js,
the Playwright package, and a browser installed in the local test environment.
`NODE_PATH` can point at the directory containing the installed Playwright
package, and `LAB2_BROWSER_PATH` can identify an existing Chrome executable.

```bash
node tests/browser_trial.cjs
```

Its default mode logs in, inspects history and polling, checks literal rendering
of an injection fixture, captures desktop/mobile screenshots, and logs out. It
does not trigger a research run. `--start-run` explicitly opts into a real run and
should be used only when a new provider-backed trial is intended. The temporary
rendering fixture is never persisted as research evidence.

Render contract and idle-wakeup helpers use repository-relative paths by default;
their override flags allow evidence collection from another checkout:

```bash
.venv/bin/python -m tests.render_smoke --output evidence/render-smoke-recheck.json
# After more than 16 minutes without contacting the service:
.venv/bin/python -m tests.render_cold_probe \
  --smoke-evidence evidence/render-smoke-recheck.json \
  --output evidence/render-cold-recheck.json \
  --confirm-root-go-and-idle
```

The smoke and cold helpers currently restrict requests to the explicitly deployed
`https://fnms-lab2-verifier.onrender.com` origin. Their valid requests contain only
blocked destinations and a zero model allowance. The cold probe's timing and
cache-loss observations are distinct from a live research/verification trial.
