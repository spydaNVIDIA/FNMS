# Immediate restart regression

The November 29 application rehearsal exposed a false “Port 8011 is occupied”
error immediately after the owned researcher process stopped. A later retry
succeeded. Read-only process inspection distinguished the new researcher's real
listener from the earlier no-listener interval; no unrelated process was stopped.

The launcher's old preflight probe used a plain socket bind. Uvicorn enables
`SO_REUSEADDR`, allowing a server to restart while its recently closed connections
remain in `TIME_WAIT`. The launcher now uses the same setting for its preflight
bind. It does not enable `SO_REUSEPORT` or permit a second active listener.

Two regressions use sockets owned by the tests on ephemeral loopback ports:

1. An existing listening socket still makes `port_available` return false.
2. After the server actively closes an accepted connection and both endpoints
   close, the port can immediately be reused by the probe.

The second regression was run against both implementations on this Mac: it failed
with the former plain-bind probe and passed with the corrected probe. All 12
launcher tests passed, and Ruff reported no findings. These checks did not restart
or signal the active application and made no provider calls.

```bash
.venv/bin/python -m pytest -q tests/test_scripts.py
```
