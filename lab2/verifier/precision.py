"""Necessary date-evidence checks, not a general claim-entailment classifier.

Only exact ISO dates directly attached to a release, launch or publication in
the claim activate this guard. It does not infer subjects, resolve relative
dates, or require every dated changelog to spell out an event-date relation.
The model remains responsible for all other meaning and qualifications.
"""

from __future__ import annotations

import calendar
from datetime import date
import re

from .evidence import normalize


ISO_DATE = r"\d{4}-\d{2}-\d{2}"
MONTH = (
    r"(?:Jan(?:uary)?|Feb(?:ruary)?|Mar(?:ch)?|Apr(?:il)?|May|Jun(?:e)?|"
    r"Jul(?:y)?|Aug(?:ust)?|Sep(?:t(?:ember)?)?|Oct(?:ober)?|Nov(?:ember)?|Dec(?:ember)?)\.?"
)
DAY = r"\d{1,2}(?:st|nd|rd|th)?"
DATE = re.compile(
    rf"(?<!\w)(?:{ISO_DATE}|{MONTH}\s+{DAY},?\s+\d{{4}}|" rf"{DAY}\s+{MONTH},?\s+\d{{4}})(?!\w)",
    re.IGNORECASE,
)
EVENT = r"(?:released|launched|published)"
RELATIVE_EVENT = re.compile(
    rf"\b(?:recently|previously|earlier|already)\s+"
    rf"(?:(?:been|publicly|officially)\s+){{0,2}}{EVENT}\b|"
    rf"\b{EVENT}\s+(?:recently|previously|earlier)\b",
    re.IGNORECASE,
)
MONTH_NUMBERS = {name[:3].lower(): index for index, name in enumerate(calendar.month_name) if name}


def _calendar_date(value: str) -> date | None:
    """Reject impossible dates; normalize common English date spellings."""
    try:
        if re.fullmatch(ISO_DATE, value):
            return date.fromisoformat(value)
        parts = re.sub(r"(?<=\d)(?:st|nd|rd|th)\b", "", value.lower())
        parts = parts.replace(",", "").replace(".", "").split()
        first, second, year = parts
        day, month = (first, second) if first.isdigit() else (second, first)
        return date(int(year), MONTH_NUMBERS[month[:3]], int(day))
    except (ValueError, KeyError):
        return None


def _dated_event(text: str, start: int, end: int) -> bool:
    """Recognize direct local grammar without deciding which subject it names.

    Deliberately skip complex clauses instead of guessing which event a cutoff,
    comparison, or observation date belongs to. The bounded date-first clause
    allows a short subject (including passive auxiliaries), not a second clause.
    """
    before = text[max(0, start - 160) : start]
    after = text[end : end + 160]
    event_before = rf"\b{EVENT}(?:\s+(?:publicly|officially|online))?\s+(?:on\s+)?$"
    field_before = r"\b(?:release|launch|publication)\s+date\s*(?:(?:is|was)\s+|:\s*)?$"
    if re.search(event_before, before, re.IGNORECASE) or re.search(
        field_before, before, re.IGNORECASE
    ):
        return True
    if not re.search(r"\bon\s+$", before, re.IGNORECASE):
        return False
    # Only inspect the subject/auxiliaries BEFORE the matched event. Later
    # consequences can contain "and" or "after" without changing its date.
    clause = re.split(r"[.;!?\n]", after, maxsplit=1)[0]
    event = re.match(
        rf",?\s+(?P<prefix>(?:[\w'’-]+\s+){{0,8}}?){EVENT}\b",
        clause,
        re.IGNORECASE,
    )
    if event is None:
        return False
    # These terms before the event indicate a cutoff or another clause, e.g.
    # "On DATE, Atlas had already released", so this narrow guard abstains.
    if re.search(
        r"\b(?:and|but|before|after|since|until|by|already|previously|earlier|recently)\b",
        event.group("prefix"),
        re.IGNORECASE,
    ):
        return False
    return True


def _event_context(text: str, start: int, end: int) -> str:
    """Keep event checks local to the date, not unrelated sentences."""
    before = re.split(r"[.;!?\n]", text[:start])[-1]
    following = re.split(r"[.;!?\n]", text[end:], maxsplit=2)
    clause = before + text[start:end] + following[0]
    # An explicit update-date field can head the immediately following sentence.
    is_update = re.search(r"\b(?:updated|update|as of)\s*:?\s*$", before, re.IGNORECASE)
    if is_update and len(following) > 1:
        clause += " " + following[1]
    return clause


def date_evidence_issue(claim_text: str, evidence: str | None) -> str | None:
    """Return a fixed rejection reason for a narrow, detectable date defect.

    Required dates always come from the original claim, so repairing a quote by
    removing its date cannot evade this check. A matching date is necessary,
    not sufficient: a date next to a different entity can still be unsupported.
    No issue means this guard abstains, not that the claim is established.
    """
    # HTML extraction can put every inline node on a separate line. Apply the
    # same mandated normalization as quotation membership before date analysis.
    claim_text = normalize(claim_text)
    required: set[date] = set()
    for match in DATE.finditer(claim_text):
        if re.fullmatch(ISO_DATE, match.group()) and _dated_event(
            claim_text, match.start(), match.end()
        ):
            parsed = _calendar_date(match.group())
            if parsed is not None:
                required.add(parsed)
    if not required:
        return None

    quoted = normalize(evidence or "")
    occurrences = [(match, _calendar_date(match.group())) for match in DATE.finditer(quoted)]
    if not required.issubset({parsed for _, parsed in occurrences if parsed is not None}):
        return "missing_event_date"

    for expected in required:
        matching = [match for match, parsed in occurrences if parsed == expected]
        contexts = [_event_context(quoted, match.start(), match.end()) for match in matching]
        relative = any(RELATIVE_EVENT.search(context) for context in contexts)
        explicit = any(_dated_event(quoted, match.start(), match.end()) for match in matching)
        if relative and not explicit:
            return "ambiguous_event_date"
        # A catalog may offer truncated date/title spans. A matching date alone
        # cannot establish an event; require event wording in its local clause.
        if not explicit and not any(re.search(rf"\b{EVENT}\b", text) for text in contexts):
            return "missing_event_date"
    return None
