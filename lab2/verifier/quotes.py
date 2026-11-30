"""Build selectable source quotations without rewriting source punctuation.

The catalogue is not an entailment check. The model must still decide whether
one quotation supports the entire claim, and the caller validates the chosen ID.
"""

from __future__ import annotations

import math
import re
from bisect import bisect_right
from collections import Counter


MAX_QUOTE_CHARS = 300
MAX_QUOTES = 8
_WORD = re.compile(r"[^\W_]+")
_STOP_WORDS = frozenset(
    "a an and are as at be been by for from has have in is it its of on or "
    "that the their these this to was were which with".split()
)


def _terms(text: str) -> set[str]:
    return set(_WORD.findall(text.casefold())) - _STOP_WORDS


def _spans(text: str, query: set[str]):
    """Offer complete sentences/lines and overlapping windows of long passages.

    A lone newline is not a sentence boundary: HTML inline nodes often insert
    one immediately before a comma. Query anchors also offer windows between
    the regular offsets, so a short relevant span can survive a long paragraph.
    """
    start = 0
    boundaries = re.finditer(r"(?<=[.!?])(?=\s|$)|\n[ \t]*\n", text)
    for end in (match.end() for match in boundaries):
        if end - start <= MAX_QUOTE_CHARS:
            yield start, end, 3
        start = end
    if len(text) - start <= MAX_QUOTE_CHARS:
        yield start, len(text), 3

    start = 0
    line_ends = []
    for line in text.splitlines(keepends=True):
        end = start + len(line)
        line_ends.append(end)
        if end - start <= MAX_QUOTE_CHARS:
            yield start, end, 1
        start = end
    # Keep neighboring instruction, explanation, and link nodes together. The
    # maximal complete-line group fits the quote limit without flattening HTML.
    for index, start in enumerate([0, *line_ends[:-1]]):
        stop = bisect_right(line_ends, start + MAX_QUOTE_CHARS)
        if stop > index + 1:
            yield start, line_ends[stop - 1], 2

    for start in range(0, len(text), MAX_QUOTE_CHARS // 2):
        yield start, min(len(text), start + MAX_QUOTE_CHARS), 0
    for match in _WORD.finditer(text):
        if match.group().casefold() in query:
            yield match.start(), min(len(text), match.start() + MAX_QUOTE_CHARS), 0
            yield max(0, match.end() - MAX_QUOTE_CHARS), match.end(), 0


def source_quotes(claim_text: str, page_text: str, max_quotes: int = MAX_QUOTES) -> dict[str, str]:
    """Return at most eight distinct, exact source substrings of <=300 chars.

    Values preserve internal whitespace, Markdown links, and punctuation. Only
    outer whitespace or a cut word at a window edge may be excluded by moving
    the slice boundaries; no characters are inserted, removed inside, or joined.
    Lexical coverage ranks candidates, with uncovered claim terms prioritized
    after each choice. Complete sentences win ties, then neighboring-line groups,
    individual lines, and finally windows that may cut across a line.
    """
    if max_quotes < 0:
        raise ValueError("Quote allowance cannot be negative")
    limit = min(max_quotes, MAX_QUOTES)
    if not limit or not page_text.strip():
        return {}
    if len(page_text) <= MAX_QUOTE_CHARS:
        return {"quote-1": page_text}

    query = _terms(claim_text)
    candidates = {}
    for start, end, boundary_quality in _spans(page_text, query):
        # Avoid presenting a cut word when a whole-word boundary is available.
        if not boundary_quality:
            if start and page_text[start - 1].isalnum() and page_text[start].isalnum():
                boundary = re.search(r"\s", page_text[start:end])
                if boundary:
                    start += boundary.end()
            if end < len(page_text) and page_text[end - 1].isalnum() and page_text[end].isalnum():
                boundaries = list(re.finditer(r"\s", page_text[start:end]))
                if boundaries:
                    end = start + boundaries[-1].start()
        quote = page_text[start:end].strip()
        if not quote:
            continue
        previous = candidates.get(quote)
        if previous is None or boundary_quality > previous[2]:
            candidates[quote] = (start, query & _terms(quote), boundary_quality)

    frequency = Counter(term for _, terms, _ in candidates.values() for term in terms)
    weights = {
        term: 1 + math.log((len(candidates) + 1) / (count + 1))
        for term, count in frequency.items()
    }
    covered: set[str] = set()
    selected = {}
    for number in range(1, min(limit, len(candidates)) + 1):
        def rank(quote):
            start, terms, boundary_quality = candidates[quote]
            return (
                sum(weights[term] for term in sorted(terms - covered)),
                sum(weights[term] for term in sorted(terms)),
                boundary_quality,
                -len(quote),
                -start,
            )

        best = max(candidates, key=rank)
        _, terms, _ = candidates.pop(best)
        selected[f"quote-{number}"] = best
        covered.update(terms)
    return selected
