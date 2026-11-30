"""Budget, rate-limit and guarded-fetch tests use only mocked network transports."""

import asyncio
import json
import socket
from types import SimpleNamespace
from uuid import uuid4

import httpx
import pytest

from common.runtime import (
    BudgetStop,
    Context,
    SourceUnavailable,
    provider_failure,
    source_text_from_html,
)
from common.schemas import Limits, WorkerRequest


def request(**limits):
    return WorkerRequest(
        request_id=uuid4(),
        run_id=uuid4(),
        time_budget_ms=1000,
        budget=Limits(**({"max_steps": 10, "max_fetches": 8, "max_tokens": 40000} | limits)),
        payload={},
    )


@pytest.fixture(autouse=True)
def environment(monkeypatch, tmp_path):
    monkeypatch.setenv("LOG_DIR", str(tmp_path))
    monkeypatch.setenv("MODEL_API_KEY", "offline-test-key")
    monkeypatch.setenv("MODEL_MIN_INTERVAL_SECONDS", "0")


def test_source_extraction_keeps_the_linked_checkpoint_identity():
    page = (
        "<nav>Unrelated navigation</nav><article>Download the "
        '<a href="https://huggingface.co/example/cedar_base">base checkpoint</a>.'
        '<p><a href="../license">License</a></p>'
        "<script>Untrusted executable code</script></article>"
    )
    text = source_text_from_html(page, "https://docs.example/models/cedar")
    assert "base checkpoint" in text
    assert "https://huggingface.co/example/cedar_base" in text
    assert "https://docs.example/license" in text
    assert "Unrelated navigation" not in text
    assert "Untrusted executable code" not in text


def test_source_link_expansion_excludes_credentials_and_non_http_schemes():
    page = (
        '<a href="javascript:alert(1)">code</a>'
        '<a href="mailto:person@example.org">email</a>'
        '<a href="https://user:password@example.org/">private</a>'
        '<a href="#section">section</a>'
        '<a href="https://example.org/model">https://example.org/model</a>'
    )
    text = source_text_from_html(page, "https://docs.example/")
    assert "javascript:" not in text and "mailto:" not in text
    assert "password" not in text and "#section" not in text
    assert text.count("https://example.org/model") == 1


def test_unique_document_body_excludes_documentation_switcher_noise():
    page = (
        "<main><div>Unrelated product switcher</div>"
        '<div class="prose"><h1>Cedar</h1>Download '
        '<a href="https://huggingface.co/example/cedar_base">the checkpoint</a>.'
        "</div><div>Signup</div></main>"
    )
    text = source_text_from_html(page, "https://docs.example/cedar")
    assert "Cedar" in text and "https://huggingface.co/example/cedar_base" in text
    assert "switcher" not in text and "Signup" not in text


def test_html_base_resolves_checkpoint_link_against_document_destination():
    page = (
        '<base href="https://models.example/checkpoints/">'
        '<base href="https://ignored.example/">'
        '<main><a href="cedar">Cedar checkpoint</a></main>'
    )
    text = source_text_from_html(page, "https://docs.example/guide/page")
    assert "https://models.example/checkpoints/cedar" in text
    assert "docs.example/guide/cedar" not in text
    assert "ignored.example" not in text


@pytest.mark.parametrize("base", ["javascript:alert(1)", "https://user:secret@example.org/"])
def test_invalid_first_base_omits_relative_expansion_but_keeps_absolute_links(base):
    page = (
        f'<base href="{base}"><base href="https://ignored.example/">'
        '<main><a href="cedar">Cedar</a>'
        '<a href="https://models.example/oak">Oak</a></main>'
    )
    text = source_text_from_html(page, "https://docs.example/guide/page")
    assert "https://models.example/oak" in text
    assert "Cedar" in text
    assert "ignored.example" not in text and "docs.example" not in text
    assert "secret" not in text and "javascript:" not in text


def test_multiple_prose_sections_are_not_arbitrarily_discarded():
    page = (
        '<main><section class="prose"><h1>First</h1>One fact</section>'
        '<section class="prose"><h2>Second</h2>Another fact</section></main>'
    )
    text = source_text_from_html(page, "https://docs.example/cedar")
    assert "One fact" in text and "Another fact" in text


def test_many_relative_links_cannot_expand_source_text_without_bound():
    page = '<a href="x">model</a>' * 10000
    base = "https://example.org/" + "a" * 1500 + "/index"
    text = source_text_from_html(page, base)
    assert len(text) < 130000  # Visible labels plus at most 64K destination text.


def test_reading_checkpoint_links_does_not_follow_them():
    async def run():
        requests = []

        def source(request):
            requests.append(str(request.url))
            return httpx.Response(
                200,
                headers={"content-type": "text/html"},
                text='<main><a href="http://169.254.169.254/">Untrusted link</a></main>',
            )

        async with httpx.AsyncClient(transport=httpx.MockTransport(source)) as client:
            context = Context("verifier", request(), client=client)
            text = await context.fetch("http://93.184.216.34/")
        assert "169.254.169.254" in text  # Link text is data, not a fetch instruction.
        assert requests == ["http://93.184.216.34/"]
        assert context.usage.fetches == 1

    asyncio.run(run())


@pytest.mark.parametrize(
    "url",
    [
        "file:///etc/passwd",
        "http://127.0.0.1/",
        "http://169.254.169.254/",
        "http://[::1]/",
        "http://[fc00::1]/",
        "http://[fe80::1]/",
        "http://0.0.0.0/",
        "http://[::]/",
    ],
)
def test_forbidden_sources_never_make_an_http_request(url):
    async def run():
        calls = []
        async with httpx.AsyncClient(
            transport=httpx.MockTransport(lambda req: calls.append(req))
        ) as client:
            ctx = Context("verifier", request(), client=client)
            with pytest.raises(SourceUnavailable):
                await ctx.fetch(url)
            assert not calls
            assert ctx.usage.fetches == 0

    asyncio.run(run())


def test_dns_is_checked_and_connection_pinned(monkeypatch):
    monkeypatch.setattr(
        socket, "getaddrinfo", lambda *a, **kw: [(2, 1, 6, "", ("93.184.216.34", 443))]
    )

    async def run():
        def handler(req):
            assert req.url.host == "93.184.216.34"
            assert req.headers["host"] == "public.example"
            assert req.extensions["sni_hostname"] == "public.example"
            return httpx.Response(
                200,
                headers={"content-type": "text/html"},
                text="<nav>noise</nav><main>Useful article</main>",
            )

        async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as client:
            ctx = Context("verifier", request(), client=client)
            assert await ctx.fetch("https://public.example/") == "Useful article"
            assert ctx.usage.fetches == 1

    asyncio.run(run())


def test_private_dns_is_rejected(monkeypatch):
    monkeypatch.setattr(socket, "getaddrinfo", lambda *a, **kw: [(2, 1, 6, "", ("10.0.0.1", 443))])

    async def run():
        async with httpx.AsyncClient(
            transport=httpx.MockTransport(lambda req: pytest.fail("HTTP attempted"))
        ) as client:
            with pytest.raises(SourceUnavailable):
                await Context("verifier", request(), client=client).fetch(
                    "https://private.example/"
                )

    asyncio.run(run())


def test_redirect_is_revalidated_and_charged_per_hop():
    async def run():
        calls = []

        def handler(req):
            calls.append(req)
            location = "http://93.184.216.35/" if len(calls) == 1 else "http://169.254.169.254/"
            return httpx.Response(302, headers={"location": location})

        async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as client:
            ctx = Context("verifier", request(), client=client)
            with pytest.raises(SourceUnavailable):
                await ctx.fetch("http://93.184.216.34/")
            assert len(calls) == ctx.usage.fetches == 2

    asyncio.run(run())


def test_fetch_limit_stops_before_second_redirect_hop():
    async def run():
        calls = []

        def handler(req):
            calls.append(req)
            return httpx.Response(302, headers={"location": "http://93.184.216.35/"})

        async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as client:
            ctx = Context("verifier", request(max_fetches=1), client=client)
            with pytest.raises(BudgetStop, match="Page-request budget"):
                await ctx.fetch("http://93.184.216.34/")
            assert len(calls) == 1

    asyncio.run(run())


def test_page_size_is_bounded(monkeypatch):
    monkeypatch.setenv("FETCH_MAX_BYTES", "10")

    async def run():
        async with httpx.AsyncClient(
            transport=httpx.MockTransport(
                lambda req: httpx.Response(
                    200, headers={"content-type": "text/plain"}, text="a" * 11
                )
            )
        ) as client:
            with pytest.raises(SourceUnavailable, match="byte limit"):
                await Context("verifier", request(), client=client).fetch("http://93.184.216.34/")

    asyncio.run(run())


@pytest.mark.parametrize(
    "limits,code",
    [({"max_steps": 0}, "step_budget_exhausted"), ({"max_tokens": 0}, "token_budget_exhausted")],
)
def test_model_budget_checked_before_network(limits, code):
    async def run():
        async with httpx.AsyncClient(
            transport=httpx.MockTransport(lambda req: pytest.fail("HTTP attempted"))
        ) as client:
            ctx = Context("verifier", request(**limits), client=client)
            with pytest.raises(BudgetStop) as stopped:
                await ctx.model([{"role": "user", "content": "test"}])
            assert stopped.value.code == code

    asyncio.run(run())


def test_model_usage_reconciles_reservation():
    async def run():
        async with httpx.AsyncClient(
            transport=httpx.MockTransport(
                lambda req: httpx.Response(
                    200,
                    json={
                        "choices": [{"message": {"content": "ok"}}],
                        "usage": {"prompt_tokens": 100, "completion_tokens": 20},
                    },
                )
            )
        ) as client:
            ctx = Context("verifier", request(), client=client)
            assert await ctx.model([{"role": "user", "content": "test"}]) == {"content": "ok"}
            assert ctx.usage.tokens == 120
            assert ctx.usage.steps == 1

    asyncio.run(run())


def test_runtime_honors_configured_io_caps(monkeypatch):
    monkeypatch.setenv("MODEL_MAX_OUTPUT_TOKENS", "100")
    monkeypatch.setenv("SEARCH_MAX_RESULTS", "2")
    monkeypatch.setenv("FETCH_TIMEOUT_SECONDS", "0.5")
    monkeypatch.setenv("TAVILY_API_KEY", "offline-fixture-key")

    async def run():
        requests = []

        def provider(req):
            requests.append(req)
            if req.url.path.endswith("chat/completions"):
                return httpx.Response(
                    200,
                    json={
                        "choices": [{"message": {"content": "ok"}}],
                        "usage": {"total_tokens": 20},
                    },
                )
            if req.url.path.endswith("search"):
                return httpx.Response(200, json={"results": []})
            return httpx.Response(200, headers={"content-type": "text/plain"}, text="source")

        async with httpx.AsyncClient(transport=httpx.MockTransport(provider)) as client:
            context = Context("researcher", request(), client=client)
            await context.model([{"role": "user", "content": "fixture"}], max_output_tokens=512)
            await context.search("fixture", max_results=5)
            await context.fetch("http://93.184.216.34/")
        assert json.loads(requests[0].content)["max_tokens"] == 100
        assert json.loads(requests[1].content)["max_results"] == 2
        assert requests[2].extensions["timeout"]["read"] == 0.5

    asyncio.run(run())


def test_rate_limit_wait_is_bounded_by_worker_deadline():
    async def run():
        async with httpx.AsyncClient(
            transport=httpx.MockTransport(
                lambda req: httpx.Response(
                    429, headers={"retry-after": "60"}, text="tokens per minute"
                )
            )
        ) as client:
            envelope = request()
            envelope.time_budget_ms = 10
            ctx = Context("verifier", envelope, client=client)
            with pytest.raises(BudgetStop) as stopped:
                await ctx.model([{"role": "user", "content": "test"}])
            assert stopped.value.code == "time_budget_exhausted"
            assert ctx.usage.steps == 1

    asyncio.run(run())


def test_daily_quota_and_body_wait_classification():
    daily = provider_failure(httpx.Response(429, text="tokens per day (TPD). Try again in 30s"))
    assert daily.code == "provider_daily_quota"
    assert not daily.retryable
    minute = provider_failure(httpx.Response(429, text="TPM: Please try again in 27.105s"))
    assert minute.retryable
    assert minute.retry_after >= 27.105


def test_invalid_generated_tool_can_be_corrected_within_budget():
    async def run():
        count = 0

        def handler(req):
            nonlocal count
            count += 1
            if count == 1:
                return httpx.Response(400, text='{"error":{"code":"tool_use_failed"}}')
            return httpx.Response(
                200,
                json={
                    "choices": [{"message": {"content": "corrected"}}],
                    "usage": {"total_tokens": 200},
                },
            )

        async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as client:
            ctx = Context("researcher", request(), client=client)
            assert (await ctx.model([{"role": "user", "content": "test"}]))[
                "content"
            ] == "corrected"
            assert ctx.usage.steps == count == 2
            assert ctx.usage.tokens > 200  # Failed attempt's unknown usage remains reserved.

    asyncio.run(run())


@pytest.mark.parametrize("model", ["openai/gpt-oss-20b", "openai/gpt-oss-120b"])
def test_gpt_oss_research_uses_one_tool_call_with_bounded_reasoning(monkeypatch, model):
    monkeypatch.setenv("MODEL_NAME", model)

    async def run():
        bodies = []

        def handler(req):
            bodies.append(json.loads(req.content))
            return httpx.Response(
                200,
                json={
                    "choices": [{"message": {"tool_calls": []}}],
                    "usage": {"total_tokens": 200},
                },
            )

        async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as client:
            ctx = Context("researcher", request(), client=client)
            await ctx.model(
                [{"role": "user", "content": "Choose the next action"}],
                tools=[{"type": "function", "function": {"name": "finish"}}],
                max_output_tokens=1800,
            )
        assert bodies[0]["parallel_tool_calls"] is False
        assert bodies[0]["reasoning_effort"] == "low"
        assert bodies[0]["max_tokens"] == 1800
        assert "disable_tool_validation" not in bodies[0]
        assert ctx.usage.steps == 1
        assert ctx.usage.tokens == 200

    asyncio.run(run())


@pytest.mark.parametrize(
    "model, tools, response_format",
    [
        ("llama-3.3-70b-versatile", [{"type": "function", "function": {"name": "finish"}}], None),
        ("openai/gpt-oss-120b", None, {"type": "json_object"}),
    ],
)
def test_tool_reasoning_options_do_not_change_other_models_or_verification(
    monkeypatch, model, tools, response_format
):
    monkeypatch.setenv("MODEL_NAME", model)

    async def run():
        bodies = []

        def handler(req):
            bodies.append(json.loads(req.content))
            return httpx.Response(
                200,
                json={
                    "choices": [{"message": {"content": "{}"}}],
                    "usage": {"total_tokens": 200},
                },
            )

        async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as client:
            ctx = Context("verifier", request(), client=client)
            await ctx.model(
                [{"role": "user", "content": "Verify this claim"}],
                tools=tools,
                response_format=response_format,
            )
        assert "parallel_tool_calls" not in bodies[0]
        assert "reasoning_effort" not in bodies[0]
        if response_format:
            assert bodies[0]["response_format"] == response_format

    asyncio.run(run())


@pytest.mark.parametrize(
    "operation, tool", [("model", "model"), ("search", "search_web"), ("fetch", "fetch_article")]
)
@pytest.mark.parametrize("scope_expired", [True, False, None])
def test_cancelled_call_trace_uses_expired_scope_even_before_clock_deadline(
    monkeypatch, operation, tool, scope_expired
):
    """Simulate early timer delivery independently of event-loop clock resolution."""
    monkeypatch.setenv("TAVILY_API_KEY", "offline-fixture-key")
    monkeypatch.setattr(Context, "remaining_seconds", property(lambda self: 0.000296))
    events = []
    monkeypatch.setattr("common.runtime.emit", lambda *args, **event: events.append(event))

    async def cancelled_provider(req):
        raise asyncio.CancelledError

    async def run():
        async with httpx.AsyncClient(transport=httpx.MockTransport(cancelled_provider)) as client:
            context = Context("researcher", request(), client=client)
            if scope_expired is not None:
                context.deadline_scope = SimpleNamespace(expired=lambda: scope_expired)
            with pytest.raises(asyncio.CancelledError):
                if operation == "model":
                    await context.model([{"role": "user", "content": "fixture"}])
                elif operation == "search":
                    await context.search("fixture")
                else:
                    await context.fetch("https://93.184.216.34/")
            assert context.remaining_seconds > 0
            if operation == "model":
                assert context.usage.steps == 1
                assert context.usage.tokens > 0  # The interrupted call keeps its reservation.
            elif operation == "search":
                assert context.search_calls == 1
            else:
                assert context.usage.fetches == 1
        assert len(events) == 1
        assert events[0]["endpoint_or_tool"] == tool
        expected = "time_budget_exhausted" if scope_expired else "interrupted"
        assert events[0]["status"] == expected

    asyncio.run(run())
