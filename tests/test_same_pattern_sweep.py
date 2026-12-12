"""Pin the finding-location contract in the prompts used by both review skills."""

from pathlib import Path

import pytest

SKILLS = Path(__file__).resolve().parents[1] / "plugins/v8ch/skills"
REVIEW_SKILLS = ("consensus-review", "post-merge-review")


def read_prompt(skill: str, agent: str) -> str:
    prompt = SKILLS / skill / "agents" / f"{agent}.md"
    return " ".join(prompt.read_text(encoding="utf-8").split())


@pytest.mark.parametrize("skill", REVIEW_SKILLS)
def test_correctness_reviewer_sweeps_for_confirmed_instances(skill: str) -> None:
    prompt = read_prompt(skill, "correctness-reviewer")
    assert (
        "For each defect you report, search the diff under review for other instances "
        "of the same defect."
    ) in prompt
    assert (
        "Search changed lines and include unchanged code only when the diff breaks it."
    ) in prompt
    assert "Confirm each instance and report one finding for the defect." in prompt
    assert (
        "List every confirmed instance in its `**Location:**` field as "
        "repository-relative `path:line` entries separated by semicolons."
    ) in prompt


@pytest.mark.parametrize("skill", REVIEW_SKILLS)
def test_review_synthesizer_preserves_supported_instances(skill: str) -> None:
    prompt = read_prompt(skill, "review-synthesizer")
    assert (
        "Merge findings into one entry when their evidence shows the same underlying "
        "defect, even if they cite different confirmed instances."
    ) in prompt
    assert (
        "When merging or publishing a finding, check each listed instance "
        "against the code."
    ) in prompt
    assert (
        "Keep every supported instance listed by any contributing reviewer "
        "in the `**Location:**` field."
    ) in prompt
    assert (
        "Deduplicate locations and keep them in first-listed order "
        "across the input reports."
    ) in prompt
    assert (
        "**Location:** <repo-relative path:line; another repo-relative path:line>"
        in (prompt)
    )


def test_consensus_review_fixer_dispositions_cover_all_instances() -> None:
    prompt = read_prompt("consensus-review", "consensus-review-fixer")
    assert (
        "For a multi-instance finding, check every instance in its "
        "`**Location:**` field."
    ) in prompt
    assert (
        "Mark it `fixed` only when every listed instance is closed and the finding "
        "meets the proof rules below, applied once per finding."
    ) in prompt
    assert (
        "Mark it `partial` when a repair leaves any listed instance open "
        "and name every remaining instance in the disposition."
    ) in prompt
