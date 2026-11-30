"""Offline checks of narrow date prerequisites, not model accuracy tests."""

import pytest

from verifier.precision import date_evidence_issue


CLAIM = "Cedar was released on 2024-07-16."


@pytest.mark.parametrize(
    "evidence",
    [
        "Cedar was released on 2024-07-16.",
        "Cedar was released on July 16, 2024.",
        "Cedar was released on July 16th, 2024.",
        "Cedar was released on 16 July 2024.",
        "Cedar was released on 16th Jul. 2024.",
        "On July 16, 2024, we released Cedar.",
        "On 2024-07-16 Cedar was publicly released.",
        "Cedar release date: July 16, 2024.",
        "[2024-07-16] We released Cedar.",
    ],
)
def test_equivalent_calendar_dates_are_accepted(evidence):
    assert date_evidence_issue(CLAIM, evidence) is None


@pytest.mark.parametrize(
    "evidence",
    [
        None,
        "",
        "Cedar was released.",
        "Cedar was released in 2024.",
        "Cedar was released on July 17, 2024.",
        "Cedar was released on 2024-07-160.",
    ],
)
def test_missing_wrong_or_partial_date_cannot_support_exact_date(evidence):
    assert date_evidence_issue(CLAIM, evidence) == "missing_event_date"


@pytest.mark.parametrize(
    "evidence",
    [
        "[2024-07-16] Cedar was recently released.",
        "[July 16th, 2024] Cedar was previously publicly released.",
        "Updated July 16, 2024. Cedar had already been released.",
        "[16 July 2024] Cedar was released earlier this year.",
        "On July 16, 2024, Cedar was recently released.",
    ],
)
def test_dated_update_with_relative_event_does_not_establish_event_day(evidence):
    assert date_evidence_issue(CLAIM, evidence) == "ambiguous_event_date"


def test_repair_cannot_remove_required_date_to_evade_guard():
    assert date_evidence_issue(CLAIM, "[2024-07-16] Cedar was recently released.")
    assert date_evidence_issue(CLAIM, "Cedar was recently released.") == "missing_event_date"


@pytest.mark.parametrize(
    "evidence",
    [
        "We previously discussed Cedar. It was released on July 16, 2024.",
        "Cedar was recently released on July 16, 2024.",
        "We previously released Birch. On July 16, 2024, we released Cedar.",
        "[2024-07-16] Cedar was recently released. Release date: July 16, 2024.",
        "Birch was previously released. [2024-07-16] We released Cedar.",
    ],
)
def test_explicit_event_date_is_not_rejected_by_other_temporal_language(evidence):
    assert date_evidence_issue(CLAIM, evidence) is None


@pytest.mark.parametrize(
    "claim",
    [
        "Cedar launched on 2024-07-16.",
        "Cedar was published on 2024-07-16.",
        "Cedar was publicly released on 2024-07-16.",
        "Cedar was released publicly on 2024-07-16.",
        "On 2024-07-16, we released Cedar.",
        "Cedar release date is 2024-07-16.",
    ],
)
def test_guard_activates_for_explicit_iso_event_dates(claim):
    assert date_evidence_issue(claim, "Cedar is available.") == "missing_event_date"


@pytest.mark.parametrize(
    "claim",
    [
        "As of 2024-07-16, Cedar was already released.",
        "Cedar was released before 2024-07-16.",
        "Cedar was released, and evaluated on 2024-07-16.",
        "The released Cedar checkpoint was evaluated on 2024-07-16.",
        "On 2024-07-16, Cedar had previously been released.",
        "Cedar was released in 2024.",
        "Cedar has 200 million parameters.",
        "Cedar was released on July 16, 2024.",
    ],
)
def test_nondated_or_out_of_scope_date_claims_remain_model_responsibility(claim):
    assert date_evidence_issue(claim, "Cedar is available.") is None


def test_each_explicit_claim_date_remains_required():
    claim = "Cedar was released on 2024-07-16. Birch was launched on 2024-08-02."
    assert (
        date_evidence_issue(claim, "Cedar was released on July 16, 2024.") == "missing_event_date"
    )
    evidence = "Cedar was released on July 16, 2024. Birch was launched on August 2nd, 2024."
    assert date_evidence_issue(claim, evidence) is None


def test_calendar_validation_accepts_leap_day_and_rejects_impossible_dates():
    claim = "Cedar was published on 2024-02-29."
    assert date_evidence_issue(claim, "Cedar was published on February 29th, 2024.") is None
    assert (
        date_evidence_issue(claim, "Cedar was published on February 30th, 2024.")
        == "missing_event_date"
    )
    assert date_evidence_issue("Cedar was released on 2023-02-29.", "No date.") is None


def test_guard_does_not_claim_to_resolve_subject_identity():
    # A no-issue result is not support; the model must reject this other subject.
    assert date_evidence_issue(CLAIM, "Birch was released on July 16, 2024.") is None


@pytest.mark.parametrize(
    "evidence",
    [
        "[2024-07-16]\nCedar\nwas recently released",
        "[2024-07-16]\r\nCedar\twas\npreviously\nreleased.",
        "[2024-07-16]&nbsp;Cedar&nbsp;was&nbsp;recently&nbsp;released.",
        "[２０２４-０７-１６]\nCedar\nwas recently released.",
    ],
)
def test_inline_node_breaks_and_html_normalization_do_not_hide_relative_event(evidence):
    assert date_evidence_issue(CLAIM, evidence) == "ambiguous_event_date"


@pytest.mark.parametrize(
    "evidence",
    [
        "2024-07-16",
        "[2024-07-16] Cedar",
        "[2024-07-16]\nCedar\n",
        "[2024-07-16] Cedar has 50 million parameters.",
        "Birch was released. [2024-07-16] Cedar.",
    ],
)
def test_truncated_date_or_title_quote_cannot_replace_event_evidence(evidence):
    assert date_evidence_issue(CLAIM, evidence) == "missing_event_date"


@pytest.mark.parametrize(
    "evidence",
    [
        "[2024-07-16]\nWe released\nCedar.",
        "Cedar\nwas released on\nJuly 16th, 2024.",
        "Release\ndate:\n16th July 2024.",
    ],
)
def test_normalization_preserves_explicit_date_and_event_positives(evidence):
    assert date_evidence_issue(CLAIM, evidence) is None


def test_claim_normalization_keeps_original_required_date_in_scope():
    claim = "Cedar\nwas released&nbsp;on\n２０２４-０７-１６."
    assert date_evidence_issue(claim, "Cedar was released.") == "missing_event_date"
    assert date_evidence_issue(claim, "Cedar was released on July 16, 2024.") is None


@pytest.mark.parametrize(
    "ending",
    [
        "and later evaluated by researchers.",
        "after an extended testing period.",
        "but remains experimental.",
    ],
)
def test_date_first_event_is_still_guarded_when_consequence_contains_clause_words(ending):
    claim = "On 2024-07-16 Cedar released its policy " + ending
    assert date_evidence_issue(claim, "Cedar released its policy.") == "missing_event_date"
    assert (
        date_evidence_issue(claim, "[2024-07-16] Cedar was recently released.")
        == "ambiguous_event_date"
    )
    assert date_evidence_issue(claim, "On July 16, 2024 Cedar released its policy.") is None


def test_date_first_release_with_trailing_compound_performance_claim():
    claim = (
        "On 2024-07-16 Cedar released the Adaptive Control (AC) recipe, "
        "achieving 10–20× faster inference speed and higher task success rates "
        "compared to standard fine-tuning."
    )
    update = (
        "[2024-07-16]\nAC (Adaptive Control recipe for robots) was recently released. "
        "It achieves 10–20× faster inference and higher task success rates."
    )
    assert date_evidence_issue(claim, update) == "ambiguous_event_date"
    assert date_evidence_issue(claim, "[2024-07-16] AC recipe") == "missing_event_date"
    assert date_evidence_issue(claim, claim.replace("2024-07-16", "July 16th, 2024")) is None
