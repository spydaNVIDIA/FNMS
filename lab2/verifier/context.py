"""Select source passages without changing their words or judging claim support.

Retrieval still happens independently in the verifier. This module only chooses
which parts of that fetched text fit in one model input. Omitted text is marked,
and the caller must validate quotations against the original full source.
"""

from __future__ import annotations

import math
import re
from collections import Counter


MAX_CONTEXT_CHARS = 14_000
OMISSION_MARKER = "\n\n[... source text omitted ...]\n\n"

# Remove grammatical words, not substantive terms such as "not" or "reportedly".
_STOP_WORDS = frozenset(
    "a an and are as at be been by for from has have in is it its of on or "
    "that the their these this to was were which with".split()
)


def _terms(text: str) -> set[str]:
    """Keep model identifiers and numbers; normalize only for matching."""
    return set(re.findall(r"[^\W_]+", text.casefold())) - _STOP_WORDS


def _chunks(text: str, width: int):
    """Partition text near paragraph/line boundaries, including all whitespace.

    HTML extraction may put each inline text node on its own line. A plain-text
    README may instead have long paragraphs. Both remain verbatim source slices;
    a paragraph longer than the window necessarily has to be split.
    """
    start = 0
    while start < len(text):
        end = min(start + width, len(text))
        if end < len(text):
            lower = start + width // 2
            for separator in ("\n\n", "\n", ". ", " "):
                boundary = text.rfind(separator, lower, end)
                if boundary >= 0:
                    end = boundary + len(separator)
                    break
        yield start, end
        start = end


def _merge(spans: list[tuple[int, int]]) -> list[tuple[int, int]]:
    merged: list[tuple[int, int]] = []
    for start, end in sorted(spans):
        if merged and start <= merged[-1][1]:
            merged[-1] = (merged[-1][0], max(end, merged[-1][1]))
        else:
            merged.append((start, end))
    return merged


def _render(text: str, spans: list[tuple[int, int]]) -> str:
    pieces = []
    previous_end = 0
    for start, end in spans:
        if start > previous_end:
            pieces.append(OMISSION_MARKER)
        pieces.append(text[start:end])
        previous_end = end
    if previous_end < len(text):
        pieces.append(OMISSION_MARKER)
    return "".join(pieces)


def select_source_context(
    claim_text: str, page_text: str, max_chars: int = MAX_CONTEXT_CHARS
) -> str:
    """Return ordered, verbatim source windows within the fixed context ceiling.

    Unique claim terms rank windows; rarer terms carry more weight. After the
    first selection, uncovered terms take priority so separate parts of a claim
    can bring in different passages. Neighbors retain local qualifications and
    negations. This is lexical selection, not a proof of support or a defense
    against source prompt injection: the caller must still treat it as data.

    The limit includes omission markers. A caller can reduce it, but cannot
    increase the verifier's 14,000-character source allowance.
    """
    if max_chars < 0:
        raise ValueError("Source context allowance cannot be negative")
    limit = min(max_chars, MAX_CONTEXT_CHARS)
    if len(page_text) <= limit:
        return page_text
    if limit <= 2 * len(OMISSION_MARKER):
        return OMISSION_MARKER[:limit]

    query = _terms(claim_text)
    # Each candidate can fit even with both leading and trailing omissions.
    available = limit - 2 * len(OMISSION_MARKER)
    width = min(1_800, max(1, available // 2))
    neighbors = min(300, (available - width) // 2)
    candidates = []
    for start, end in _chunks(page_text, width):
        span = (max(0, start - neighbors), min(len(page_text), end + neighbors))
        terms = query & _terms(page_text[span[0] : span[1]])
        if terms:
            candidates.append((span, terms))

    if not candidates:
        return page_text[: limit - len(OMISSION_MARKER)] + OMISSION_MARKER

    frequency = Counter(term for _, terms in candidates for term in terms)
    weights = {
        term: 1 + math.log((len(candidates) + 1) / (count + 1)) for term, count in frequency.items()
    }
    selected: list[tuple[int, int]] = []
    covered: set[str] = set()
    while candidates:
        # Sort the term sets too: hash randomization must not affect float sums.
        def rank(candidate):
            span, terms = candidate
            return (
                sum(weights[term] for term in sorted(terms - covered)),
                sum(weights[term] for term in sorted(terms)),
                -span[0],
            )

        # Re-rank only after adding a passage. Repeatedly ranking every rejected
        # window would become quadratic for a large, repetitive source page.
        candidates.sort(key=rank, reverse=True)
        for index, (span, terms) in enumerate(candidates):
            expanded = _merge([*selected, span])
            if expanded != selected and len(_render(page_text, expanded)) <= limit:
                selected = expanded
                covered.update(terms)
                candidates.pop(index)
                break
        else:
            break

    return _render(page_text, selected)
