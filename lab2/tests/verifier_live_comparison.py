"""Compare two verifier versions with live models and identical frozen source pages.

This is a controlled verifier diagnostic, not a worker-HTTP deployment trial or
a new tracker report. It never searches, writes the app database, or changes
historical reports. Full source text stays in ignored .state/comparison; the
requested output contains only judgments, short excerpts, hashes, and accounting.
"""

from __future__ import annotations

import argparse
import asyncio
from contextlib import contextmanager
from dataclasses import dataclass, field
from datetime import UTC, datetime
import hashlib
import importlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import time
import types
from urllib.parse import urlsplit
from uuid import uuid4

from dotenv import dotenv_values
import yaml

from common.runtime import BudgetStop, Context, ProviderFailure, SourceUnavailable
from common.schemas import Claim, Limits, Usage, WorkerRequest
from scripts.manage import MODEL_ENV


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_ROWS = [2, 3, 5, 7, 8, 9, 11, 4, 14]
STOP_CODES = {
    "provider_authentication",
    "provider_daily_quota",
    "provider_payment",
    "live_calls_disabled",
}


def sha256(value: str | bytes) -> str:
    return hashlib.sha256(value.encode() if isinstance(value, str) else value).hexdigest()


def select_cases(audit: dict, rows: list[int]) -> list[dict]:
    observations = audit["claims_to_hand_check"]
    if (
        not rows
        or len(set(rows)) != len(rows)
        or any(row < 1 or row > len(observations) for row in rows)
    ):
        raise ValueError("Rows must be unique, valid one-based audit positions")
    cases = []
    for row in rows:
        original = observations[row - 1]
        expected = original.get("source_support")
        if expected not in {"supported", "unsupported", "unresolved"}:
            raise ValueError(f"Audit row {row} has no reviewed source_support")
        claim = Claim.model_validate(
            {key: original[key] for key in ("claim_id", "text", "source_url")}
        )
        cases.append(
            {
                "row": row,
                "claim": claim,
                "expected": expected,
                "historical_run_id": original["run_id"],
                "historical_verdict": original["verdict"],
            }
        )
    return cases


@contextmanager
def baseline_module(repository: Path, revision: str, directory: Path):
    """Load only the specified old verifier files; both arms share today's runtime."""
    if not re.fullmatch(r"[0-9a-fA-F]{7,40}", revision):
        raise ValueError("Baseline revision must be a commit hash")
    commit = subprocess.check_output(
        ["git", "rev-parse", f"{revision}^{{commit}}"],
        cwd=repository,
        text=True,
        stderr=subprocess.DEVNULL,
    ).strip()
    directory.mkdir(parents=True)
    hashes = {}
    for name in ("agent.py", "evidence.py"):
        data = subprocess.check_output(
            ["git", "show", f"{commit}:lab2/verifier/{name}"],
            cwd=repository,
            stderr=subprocess.DEVNULL,
        )
        (directory / name).write_bytes(data)
        hashes[name] = sha256(data)
    namespace = "_comparison_baseline_" + uuid4().hex
    package = types.ModuleType(namespace)
    package.__path__ = [str(directory)]
    sys.modules[namespace] = package
    try:
        module = importlib.import_module(namespace + ".agent")
        yield module, {"commit": commit, "file_sha256": hashes}
    finally:
        for name in list(sys.modules):
            if name == namespace or name.startswith(namespace + "."):
                sys.modules.pop(name, None)


@dataclass
class Pace:
    last_started: float = 0.0


class ComparisonContext(Context):
    """Keep normal runtime enforcement and carry pacing across sequential contexts."""

    def __init__(self, request, pace, *, client=None):
        super().__init__("verifier", request, client=client)
        self.pace = pace
        self.model_inputs = []
        self.page_characters = 0

    async def model(self, messages, **kwargs):
        self._last_model_started = max(self._last_model_started, self.pace.last_started)
        source_text = None
        for message in messages:
            if message.get("role") != "user":
                continue
            try:
                data = json.loads(message["content"])
                if isinstance(data, dict) and isinstance(data.get("source_text"), str):
                    source_text = data["source_text"]
            except (ValueError, TypeError, KeyError):
                pass
        before = self.usage.steps
        entry = {
            "messages_sha256": sha256(json.dumps(messages, sort_keys=True)),
            "message_characters": sum(len(str(item.get("content", ""))) for item in messages),
            "input_source_characters": len(source_text) if source_text is not None else None,
            "source_selection_shorter_than_page": len(source_text) < self.page_characters
            if source_text is not None
            else None,
        }
        try:
            return await super().model(messages, **kwargs)
        finally:
            self.pace.last_started = max(self.pace.last_started, self._last_model_started)
            entry["provider_attempts"] = self.usage.steps - before
            self.model_inputs.append(entry)


@dataclass
class ArmBudget:
    max_steps: int
    max_tokens: int
    usage: Usage = field(default_factory=Usage)

    def remaining(self, original: dict) -> Limits:
        return Limits(
            max_steps=min(original["max_steps"], max(0, self.max_steps - self.usage.steps)),
            max_fetches=original["max_fetches"],
            max_tokens=min(original["max_tokens"], max(0, self.max_tokens - self.usage.tokens)),
        )

    def charge(self, usage: Usage):
        self.usage.steps += usage.steps
        self.usage.fetches += usage.fetches
        self.usage.tokens += usage.tokens


class QuoteAllowance:
    """Bound all published excerpts conservatively by source hostname."""

    def __init__(self):
        self.used = {}

    def describe(self, evidence: str | None, url: str) -> dict:
        if evidence is None:
            return {"evidence_excerpt": None, "evidence_sha256": None, "evidence_characters": 0}
        host = urlsplit(url).hostname or url
        words = evidence.split()
        count = min(8, len(words), max(0, 25 - self.used.get(host, 0)))
        self.used[host] = self.used.get(host, 0) + count
        return {
            "evidence_excerpt": " ".join(words[:count]) if count else None,
            "evidence_sha256": sha256(evidence),
            "evidence_characters": len(evidence),
            "evidence_excerpt_abbreviated": count < len(words),
        }


def new_request(run_id, milliseconds, limits, claims):
    return WorkerRequest(
        request_id=uuid4(),
        run_id=run_id,
        time_budget_ms=milliseconds,
        budget=limits,
        payload={"claims": [claim.model_dump() for claim in claims]},
    )


def usage_delta(after: Usage, before: dict) -> dict:
    return {key: value - before[key] for key, value in after.model_dump().items()}


def summarize(rows):
    pairs = [row for row in rows if row["comparable"]]
    return {
        "requested_cases": len(rows),
        "comparable_cases": len(pairs),
        "not_comparable_cases": len(rows) - len(pairs),
        "baseline_correct": sum(row["baseline"]["correct"] for row in pairs),
        "updated_correct": sum(row["updated"]["correct"] for row in pairs),
        "improved_cases": sum(
            not row["baseline"]["correct"] and row["updated"]["correct"] for row in pairs
        ),
        "regressed_cases": sum(
            row["baseline"]["correct"] and not row["updated"]["correct"] for row in pairs
        ),
    }


async def compare(
    cases,
    modules,
    allocation,
    *,
    output,
    private_dir,
    max_steps=12,
    max_tokens=120000,
    context_factory=ComparisonContext,
    provenance=None,
):
    """Evaluate at most three claims per original worker allowance, sequentially."""
    output, private_dir = Path(output), Path(private_dir)
    trace_dir = output.parent / (output.stem + "-traces")
    if output.exists() or trace_dir.exists():
        raise ValueError("Choose a new output path; comparison evidence is never overwritten")
    output.parent.mkdir(parents=True, exist_ok=True)
    trace_dir.mkdir()
    private_dir.mkdir(parents=True, exist_ok=True)
    os.environ["LOG_DIR"] = str(trace_dir)
    run_id, pace, quotes = uuid4(), Pace(), QuoteAllowance()
    budgets = {arm: ArmBudget(max_steps, max_tokens) for arm in modules}
    rows = [
        {
            "row": case["row"],
            **case["claim"].model_dump(),
            "expected_from_review": case["expected"],
            "historical_run_id": case["historical_run_id"],
            "historical_verdict": case["historical_verdict"],
            "source": None,
            "baseline": {"status": "not_attempted"},
            "updated": {"status": "not_attempted"},
            "comparable": False,
        }
        for case in cases
    ]
    result = {
        "kind": "controlled_live_verifier_comparison",
        "run_id": str(run_id),
        "started_at": datetime.now(UTC).isoformat(),
        "status": "running",
        "method": "Both verifier versions receive the same Claim and independently fetched full page. Their own source selection/prompt may differ. No expected judgments enter model input.",
        "limitations": "Current-source diagnostic, not historical-context reconstruction, worker HTTP testing, or a new tracker report. The reviewed cases were used to guide the fix and are not a held-out accuracy estimate.",
        "model": os.getenv("MODEL_NAME", "openai/gpt-oss-120b"),
        "model_min_interval_seconds": float(os.getenv("MODEL_MIN_INTERVAL_SECONDS", "45")),
        "original_worker_allocation": allocation,
        "global_limits_per_arm": {"max_steps": max_steps, "max_tokens": max_tokens},
        "trace_path": str(trace_dir / "verifier.jsonl"),
        "private_source_cache": str(private_dir / "pages"),
        "code": provenance or {},
        "chunks": [],
        "cases": rows,
        "search_calls": 0,
        "database_writes": 0,
    }
    pages = {}
    stop_reason = None

    def save():
        result["usage_per_arm"] = {
            arm: budget.usage.model_dump() for arm, budget in budgets.items()
        }
        result["summary"] = summarize(rows)
        output.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n")

    save()
    try:
        for start in range(0, len(cases), 3):
            if stop_reason:
                break
            batch = cases[start : start + 3]
            source_request = new_request(
                run_id,
                allocation["time_budget_ms"],
                Limits(max_steps=0, max_fetches=allocation["budget"]["max_fetches"], max_tokens=0),
                [case["claim"] for case in batch],
            )
            fetch_context = context_factory(source_request, pace)
            try:
                for case, row in zip(batch, rows[start : start + 3]):
                    url = case["claim"].source_url
                    if url not in pages:
                        fetched_at = datetime.now(UTC).isoformat()
                        try:
                            text = await fetch_context.fetch(url)
                            digest = sha256(text)
                            cache = private_dir / "pages" / (sha256(url) + ".txt")
                            cache.parent.mkdir(exist_ok=True)
                            cache.write_text(text)
                            cache.chmod(0o600)
                            pages[url] = (
                                text,
                                {
                                    "status": "fetched",
                                    "text_sha256": digest,
                                    "characters": len(text),
                                    "fetched_at": fetched_at,
                                },
                            )
                        except (SourceUnavailable, BudgetStop) as exc:
                            pages[url] = (
                                None,
                                {
                                    "status": "unavailable",
                                    "reason": getattr(exc, "code", "source_unavailable"),
                                    "fetched_at": fetched_at,
                                },
                            )
                    row["source"] = pages[url][1]
            finally:
                await fetch_context.close()
                result["chunks"].append(
                    {
                        "kind": "source_fetch",
                        "request_id": str(source_request.request_id),
                        "usage": fetch_context.usage.model_dump(),
                    }
                )

            for arm, module in modules.items():
                if stop_reason:
                    break
                request = new_request(
                    run_id,
                    allocation["time_budget_ms"],
                    budgets[arm].remaining(allocation["budget"]),
                    [case["claim"] for case in batch],
                )
                context = context_factory(request, pace)
                chunk = {
                    "kind": "model_comparison",
                    "arm": arm,
                    "request_id": str(request.request_id),
                    "rows": [case["row"] for case in batch],
                    "budget": request.budget.model_dump(),
                }
                chunk_stopped = None
                try:
                    for case, row in zip(batch, rows[start : start + 3]):
                        page, source = pages[case["claim"].source_url]
                        if chunk_stopped or page is None:
                            row[arm] = {
                                "status": "not_attempted",
                                "reason": chunk_stopped or source["reason"],
                            }
                            continue
                        before, began = context.usage.model_dump(), time.monotonic()
                        input_start = len(context.model_inputs)
                        context.page_characters = len(page)
                        observation = {
                            "request_id": str(request.request_id),
                            "page_text_sha256": source["text_sha256"],
                        }
                        try:
                            async with asyncio.timeout(context.remaining_seconds) as deadline:
                                context.deadline_scope = deadline
                                verdict = await module.assess_claim(case["claim"], page, context)
                            verdict_path = (
                                private_dir / "verdicts" / arm / f"row-{case['row']}.json"
                            )
                            verdict_path.parent.mkdir(parents=True, exist_ok=True)
                            verdict_path.write_text(verdict.model_dump_json(indent=2) + "\n")
                            verdict_path.chmod(0o600)
                            observation.update(
                                status="complete",
                                verdict=verdict.verdict,
                                private_verdict_path=str(verdict_path),
                                correct=verdict.verdict == case["expected"]
                                if case["expected"] != "unresolved"
                                else None,
                                **quotes.describe(verdict.evidence, case["claim"].source_url),
                            )
                        except (BudgetStop, TimeoutError) as exc:
                            chunk_stopped = getattr(exc, "code", "time_budget_exhausted")
                            observation.update(status="partial", reason=chunk_stopped)
                        except ProviderFailure as exc:
                            observation.update(status="failed", reason=exc.code)
                            if exc.code in STOP_CODES:
                                stop_reason = chunk_stopped = exc.code
                        finally:
                            observation.update(
                                usage=usage_delta(context.usage, before),
                                elapsed_seconds=round(time.monotonic() - began, 6),
                                model_inputs=context.model_inputs[input_start:],
                            )
                            row[arm] = observation
                            row["comparable"] = all(
                                row[name].get("status") == "complete"
                                and row[name].get("correct") is not None
                                for name in modules
                            )
                            save()
                finally:
                    await context.close()
                    budgets[arm].charge(context.usage)
                    chunk["usage"] = context.usage.model_dump()
                    result["chunks"].append(chunk)
                    save()
    except BaseException:
        result["status"] = "interrupted"
        raise
    finally:
        if result["status"] != "interrupted":
            result["status"] = "complete" if all(row["comparable"] for row in rows) else "partial"
        result["stop_reason"] = stop_reason
        if stop_reason:
            for row in rows:
                for arm in modules:
                    if row[arm]["status"] == "not_attempted":
                        row[arm].setdefault("reason", stop_reason)
        result["finished_at"] = datetime.now(UTC).isoformat()
        save()
    return result


def configure(env_file: Path, policy: dict):
    values = dotenv_values(env_file)
    for name in MODEL_ENV:
        value = os.getenv(name, values.get(name))
        if value is not None:
            os.environ[name] = value
    if os.getenv("LIVE_CALLS_APPROVED", "").lower() != "true" or not os.getenv("MODEL_API_KEY"):
        raise ValueError("Configured live-call approval and MODEL_API_KEY are required")
    os.environ["MODEL_MIN_INTERVAL_SECONDS"] = str(
        max(45, float(os.getenv("MODEL_MIN_INTERVAL_SECONDS", "45")))
    )
    os.environ.setdefault("MODEL_MAX_OUTPUT_TOKENS", str(policy["model"]["max_output_tokens"]))
    for key, policy_field in [
        ("FETCH_TIMEOUT_SECONDS", "timeout_seconds"),
        ("FETCH_MAX_BYTES", "max_bytes"),
        ("FETCH_MAX_REDIRECTS", "max_redirects"),
    ]:
        os.environ.setdefault(key, str(policy["fetch"][policy_field]))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--env", type=Path, required=True)
    parser.add_argument("--audit", type=Path, default=ROOT / "evidence/claim-audit.json")
    parser.add_argument("--repository", type=Path, default=ROOT.parent)
    parser.add_argument("--baseline-ref", default="6faadc5")
    parser.add_argument("--config", type=Path, default=ROOT / "config.yaml")
    parser.add_argument("--rows", type=int, nargs="+", default=DEFAULT_ROWS)
    parser.add_argument("--max-model-calls-per-arm", type=int, choices=range(1, 13), default=12)
    parser.add_argument("--max-tokens-per-arm", type=int, default=120000)
    args = parser.parse_args()
    if not 1 <= args.max_tokens_per_arm <= 120000:
        parser.error("Token allowance per arm must be between 1 and 120000")
    try:
        policy = yaml.safe_load(args.config.read_text())
        cases = select_cases(json.loads(args.audit.read_text()), args.rows)
        configure(args.env, policy)
        from verifier import agent as updated

        private_dir = ROOT / ".state/comparison" / str(uuid4())
        private_dir.mkdir(parents=True)
        (private_dir / "updated-code").mkdir()
        hashes = {}
        for path in (ROOT / "verifier").glob("*.py"):
            hashes[path.name] = sha256(path.read_bytes())
            shutil.copy2(path, private_dir / "updated-code" / path.name)
        with baseline_module(args.repository, args.baseline_ref, private_dir / "baseline-code") as (
            baseline,
            baseline_info,
        ):
            result = asyncio.run(
                compare(
                    cases,
                    {"baseline": baseline, "updated": updated},
                    policy["workers"]["verifier"],
                    output=args.output.resolve(),
                    private_dir=private_dir,
                    max_steps=args.max_model_calls_per_arm,
                    max_tokens=args.max_tokens_per_arm,
                    provenance={
                        "baseline": baseline_info,
                        "updated": {"file_sha256": hashes},
                        "shared_runtime_sha256": sha256((ROOT / "common/runtime.py").read_bytes()),
                    },
                )
            )
        print(
            json.dumps(
                {
                    "status": result["status"],
                    "summary": result["summary"],
                    "usage_per_arm": result["usage_per_arm"],
                    "output": str(args.output),
                },
                indent=2,
            )
        )
        return 0 if result["status"] == "complete" else 1
    except (OSError, ValueError, subprocess.SubprocessError) as exc:
        print(
            f"Comparison stopped: {type(exc).__name__}; check paths, audit, and configuration",
            file=sys.stderr,
        )
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
