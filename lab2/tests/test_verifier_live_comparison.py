"""Offline checks of the live diagnostic's isolation, caps, and honest reporting."""

import asyncio
import json
import sys
import time
from types import SimpleNamespace
from uuid import uuid4

import httpx
import pytest

from common.schemas import Limits, Verdict
from tests.verifier_live_comparison import (
    ComparisonContext,
    Pace,
    QuoteAllowance,
    baseline_module,
    compare,
    new_request,
    select_cases,
    sha256,
)


PAGE = "Project X publishes model weights. This full page must remain private."
URL = "https://93.184.216.34/article"
ALLOCATION = {
    "time_budget_ms": 360000,
    "budget": {"max_steps": 7, "max_fetches": 8, "max_tokens": 60000},
}


@pytest.fixture(autouse=True)
def offline_settings(monkeypatch, tmp_path):
    monkeypatch.setenv("MODEL_API_KEY", "offline-test-key")
    monkeypatch.setenv("MODEL_BASE_URL", "https://model.test/v1")
    monkeypatch.setenv("MODEL_MIN_INTERVAL_SECONDS", "0")
    monkeypatch.setenv("LOG_DIR", str(tmp_path / "logs"))


def cases(count=2, url=URL):
    audit = {
        "claims_to_hand_check": [
            {
                "claim_id": f"claim-{index}",
                "text": "Project X publishes model weights.",
                "source_url": url,
                "run_id": str(uuid4()),
                "verdict": "unsupported",
                "source_support": "supported",
                "rationale": "DO NOT SEND REVIEWED ANSWERS TO THE MODEL",
            }
            for index in range(count)
        ]
    }
    return select_cases(audit, list(range(1, count + 1)))


def harness(status=200, calls_per_claim=1):
    requests, received = [], []

    def transport(request):
        requests.append(request)
        if request.method == "GET":
            return httpx.Response(200, text=PAGE, headers={"content-type": "text/plain"})
        if status != 200:
            return httpx.Response(status, text="daily quota exhausted")
        data = json.loads(json.loads(request.content)["messages"][-1]["content"])
        verdict = {
            "claim_id": data["claim_id"],
            "verdict": "supported",
            "evidence": "publishes model weights",
        }
        return httpx.Response(
            200,
            json={
                "choices": [{"message": {"content": json.dumps(verdict)}}],
                "usage": {"total_tokens": 20},
            },
        )

    class OfflineContext(ComparisonContext):
        async def close(self):
            await self.client.aclose()

    def factory(request, pace):
        return OfflineContext(
            request, pace, client=httpx.AsyncClient(transport=httpx.MockTransport(transport))
        )

    async def assess_claim(claim, page, context):
        received.append((claim.model_dump(), page))
        for _ in range(calls_per_claim):
            response = await context.model(
                [
                    {
                        "role": "user",
                        "content": json.dumps({**claim.model_dump(), "source_text": page}),
                    }
                ]
            )
        return Verdict.model_validate(json.loads(response["content"]))

    return factory, SimpleNamespace(assess_claim=assess_claim), requests, received


def run_comparison(tmp_path, *, count=2, status=200, calls_per_claim=1, **kwargs):
    factory, module, requests, received = harness(status, calls_per_claim)
    output = tmp_path / "result.json"
    result = asyncio.run(
        compare(
            cases(count),
            {"baseline": module, "updated": module},
            ALLOCATION,
            output=output,
            private_dir=tmp_path / "private",
            context_factory=factory,
            **kwargs,
        )
    )
    return result, requests, received, output


def test_same_independent_page_for_both_arms_without_review_leakage(tmp_path):
    result, requests, received, output = run_comparison(tmp_path)
    assert result["status"] == "complete"
    assert result["summary"]["comparable_cases"] == 2
    assert result["summary"]["updated_correct"] == 2
    assert [request.method for request in requests].count("GET") == 1
    assert [request.method for request in requests].count("POST") == 4
    assert all(page == PAGE for _, page in received)
    assert all(set(claim) == {"claim_id", "text", "source_url"} for claim, _ in received)
    model_input = " ".join(
        request.content.decode() for request in requests if request.method == "POST"
    )
    assert "source_support" not in model_input
    assert "REVIEWED ANSWERS" not in model_input
    assert PAGE not in output.read_text()
    assert next((tmp_path / "private/pages").iterdir()).read_text() == PAGE
    private_verdict = json.loads((tmp_path / "private/verdicts/baseline/row-1.json").read_text())
    assert private_verdict == {
        "claim_id": "claim-0",
        "verdict": "supported",
        "evidence": "publishes model weights",
    }
    assert result["usage_per_arm"]["baseline"]["steps"] == 2
    assert all(row["baseline"]["page_text_sha256"] == sha256(PAGE) for row in result["cases"])
    assert json.loads(output.read_text()) == result


def test_global_provider_attempt_cap_survives_multiple_chunks_and_repairs(tmp_path):
    result, requests, _, _ = run_comparison(tmp_path, count=9, calls_per_claim=2)
    assert sum(request.method == "POST" for request in requests) == 24
    assert all(usage["steps"] == 12 for usage in result["usage_per_arm"].values())
    assert result["status"] == "partial"
    assert result["summary"]["comparable_cases"] == 6
    assert result["cases"][6]["baseline"]["reason"] == "step_budget_exhausted"
    assert "verdict" not in result["cases"][6]["baseline"]
    assert result["cases"][7]["updated"]["status"] == "not_attempted"


@pytest.mark.parametrize(
    ("status", "reason"),
    [(401, "provider_authentication"), (402, "provider_payment"), (429, "provider_daily_quota")],
)
def test_account_failures_stop_both_arms_without_fabricated_results(tmp_path, status, reason):
    result, requests, _, _ = run_comparison(tmp_path, status=status)
    assert sum(request.method == "POST" for request in requests) == 1
    assert result["status"] == "partial"
    assert result["stop_reason"] == reason
    assert result["usage_per_arm"]["baseline"]["steps"] == 1
    assert result["usage_per_arm"]["baseline"]["tokens"] > 0
    assert result["cases"][0]["updated"] == {"status": "not_attempted", "reason": reason}
    assert result["summary"]["comparable_cases"] == 0


def test_shared_pacing_carries_across_separate_contexts(monkeypatch):
    monkeypatch.setenv("MODEL_MIN_INTERVAL_SECONDS", "0.035")
    factory, module, _, _ = harness()

    async def exercise():
        pace, starts = Pace(), []
        for _ in range(2):
            request = new_request(uuid4(), 1000, Limits(**ALLOCATION["budget"]), [])
            context = factory(request, pace)
            try:
                await module.assess_claim(cases(1)[0]["claim"], PAGE, context)
                starts.append(context._last_model_started)
            finally:
                await context.close()
        return starts

    started = time.monotonic()
    first, second = asyncio.run(exercise())
    assert second - first >= 0.03
    assert time.monotonic() - started < 1


def test_snapshot_fetch_keeps_real_ssrf_guard(tmp_path):
    factory, module, requests, _ = harness()
    result = asyncio.run(
        compare(
            cases(url="http://127.0.0.1/private"),
            {"baseline": module, "updated": module},
            ALLOCATION,
            output=tmp_path / "result.json",
            private_dir=tmp_path / "private",
            context_factory=factory,
        )
    )
    assert requests == []
    assert result["summary"]["comparable_cases"] == 0
    assert result["cases"][0]["source"]["status"] == "unavailable"


def test_baseline_is_loaded_from_pinned_files_and_namespace_is_removed(monkeypatch, tmp_path):
    commit = "a" * 40
    files = {"agent.py": b"from .evidence import VALUE\n", "evidence.py": b"VALUE = 42\n"}

    def git(args, **kwargs):
        if args[1] == "rev-parse":
            return commit + "\n"
        assert args[2].startswith(commit + ":lab2/verifier/")
        return files[args[2].split("/")[-1]]

    monkeypatch.setattr("tests.verifier_live_comparison.subprocess.check_output", git)
    with baseline_module(tmp_path, "6faadc5", tmp_path / "baseline") as (module, info):
        namespace = module.__name__.split(".")[0]
        assert module.VALUE == 42
        assert info == {
            "commit": commit,
            "file_sha256": {key: sha256(value) for key, value in files.items()},
        }
    assert not any(name.startswith(namespace) for name in sys.modules)


def test_published_quote_allowance_is_shared_per_source_host():
    allowance = QuoteAllowance()
    quote = "one two three four five six seven eight nine ten"
    previews = [allowance.describe(quote, f"https://example.com/{index}") for index in range(8)]
    assert sum(len((item["evidence_excerpt"] or "").split()) for item in previews) == 25
    assert all(item["evidence_sha256"] == sha256(quote) for item in previews)


def test_existing_evidence_is_never_overwritten(tmp_path):
    output = tmp_path / "result.json"
    output.write_text("original evidence")
    with pytest.raises(ValueError, match="never overwritten"):
        run_comparison(tmp_path)
    assert output.read_text() == "original evidence"
