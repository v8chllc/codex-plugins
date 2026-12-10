import re
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent
SPEC_ROOT = REPO_ROOT / "plugins" / "v8ch" / "skills" / "spec"

FRONTMATTER_KEYS = (
    "type",
    "status",
    "version",
    "created",
    "updated",
    "source",
    "tracking",
    "supersedes",
    "related",
)

EVIDENCE_LABELS = (
    "Decisions:",
    "Codebase findings:",
    "Artifacts:",
    "Research:",
    "Assumptions:",
)

SEEDED_EDGE_LABELS = (
    "Empty/null input:",
    "Permissions/visibility:",
    "Duplicate or idempotent operation:",
    "Concurrency/race condition:",
    "Error handling and user-visible failure:",
    "Data safety, migration, or rollback risk:",
)

ROUTES = ("feature", "change-set", "chore", "spike")


def _read(name: str) -> str:
    return (SPEC_ROOT / name).read_text(encoding="utf-8")


def _split_frontmatter(text: str) -> tuple[list[str], str]:
    lines = text.split("\n")
    assert lines[0] == "---", "document must begin with a bare `---` line"
    closing = lines.index("---", 1)
    return lines[1:closing], "\n".join(lines[closing + 1 :])


def _section(body: str, heading: str) -> str:
    lines = body.split("\n")
    start = lines.index(heading)
    for index in range(start + 1, len(lines)):
        if lines[index].startswith("## "):
            return "\n".join(lines[start + 1 : index])
    return "\n".join(lines[start + 1 :])


@pytest.mark.parametrize("route", ROUTES)
def test_template_frontmatter_key_set_and_order(route: str) -> None:
    frontmatter, body = _split_frontmatter(_read(f"{route}.md"))

    matches = (re.match(r"^([A-Za-z_][A-Za-z0-9_]*):", line) for line in frontmatter)
    keys = [match.group(1) for match in matches if match]
    assert tuple(keys) == FRONTMATTER_KEYS

    values = dict(line.split(":", 1) for line in frontmatter)
    assert values["tracking"].strip() == "[]"
    assert values["related"].strip() == "[]"
    assert values["supersedes"].strip() == "null"

    assert body.startswith("\n# ")
    assert not body.startswith("\n\n# ")


@pytest.mark.parametrize("route", ROUTES)
def test_template_summary_carries_no_status_line(route: str) -> None:
    _, body = _split_frontmatter(_read(f"{route}.md"))

    summary = _section(body, "## Summary")
    assert re.search(r"^\s*[-*]?\s*Status:", summary, flags=re.M) is None


@pytest.mark.parametrize("route", ROUTES)
def test_template_source_and_evidence_bullets_and_placement(route: str) -> None:
    _, body = _split_frontmatter(_read(f"{route}.md"))

    headings = [line for line in body.split("\n") if line.startswith("## ")]
    assert headings.count("## Source and Evidence") == 1
    index = headings.index("## Source and Evidence")
    assert headings[index - 1] == "## Summary"
    assert headings[index + 1] == "## Scope"

    section = _section(body, "## Source and Evidence")
    labels = re.findall(r"^\s*[-*]\s+([A-Za-z][A-Za-z ]*:)", section, flags=re.M)
    assert tuple(labels) == EVIDENCE_LABELS


def test_skill_documents_frontmatter_and_evidence_rules() -> None:
    normalized_skill = " ".join(_read("SKILL.md").split())

    for key in FRONTMATTER_KEYS:
        assert f"`{key}`" in normalized_skill
    for label in EVIDENCE_LABELS:
        assert f"`{label}`" in normalized_skill

    required_guidance = (
        "exactly these nine keys, always present, always in this order",
        "never reorder the keys",
        "`## Summary` carries no `Status:` line",
        "immediately after `## Summary` and immediately before `## Scope`",
        "`None recorded.`",
    )
    for guidance in required_guidance:
        assert guidance in normalized_skill


def test_skill_documents_mechanism_shape_rule() -> None:
    normalized_skill = " ".join(_read("SKILL.md").split())

    required_guidance = (
        "When a criterion requires a new mechanism (a section, field, row or rule), "
        "pin its exact shape and the phrases a check can find, so a command can "
        "decide it and a builder has nothing open to elaborate.",
        "Leave out open-ended requirements, for example recording with "
        "available evidence.",
        "Pin only what a check needs: do not design properties that follow from "
        "the definition, or choices an approved decision already settles.",
    )
    for guidance in required_guidance:
        assert guidance in normalized_skill


def test_skill_documents_clarify_step_before_quality_gate_and_save() -> None:
    skill = _read("SKILL.md")
    normalized_skill = " ".join(skill.split())

    clarify = skill.index("### Step 2: Clarify (bounded)")
    gate = skill.index("### Step 3: Pre-save quality gate")
    save = skill.index("### Step 4: Save the file")
    revise = skill.index("### Step 5: Revise an existing spec")
    assert clarify < gate < save < revise

    required_guidance = (
        "Ask at most three questions, in one batch",
        "at most once per save",
        "must not reopen planning",
        "At least one explicit non-goal is recorded under `### Out of Scope`",
        "names an observable outcome, not an intention",
        "never blocks a save on a non-material gap",
    )
    for guidance in required_guidance:
        assert guidance in normalized_skill


def test_hidden_complexity_check_precedes_generation() -> None:
    skill = _read("SKILL.md")
    check = skill.index("### Hidden-complexity check")
    generate = skill.index("### Step 1: Generate the spec")
    assert skill.index("### Trigger") < check < generate
    section = skill[check:generate]
    indicators = section.split("An indicator that applies", 1)[0]
    assert re.findall(r"^\| `([a-z-]+)` \|", indicators, flags=re.M) == [
        "moved-base",
        "several-writers",
        "aggregated-or-unknown",
        "major-upgrade",
        "baseline-gates",
    ]
    assert "An indicator that applies is a spike by default." in section
    assert "Treat an indicator you cannot rule out as one that applies." in section
    assert skill.count("PLANNING ONLY") == 1
    assert "even in a scratch copy" in skill


def test_spike_is_in_route_lists_and_guidelines() -> None:
    raw = _read("SKILL.md")
    skill = " ".join(raw.split())
    assert "**Spike**:" in _section(raw, "## Route Guidelines")
    assert not re.search(
        r"Feature \| Change-set \| Chore[]>]|"
        r"`Feature`, `Change-set`, or `Chore`|"
        r"\*\*Feature\*\*, \*\*Change-set\*\*, or \*\*Chore\*\*",
        skill,
    )


def test_skill_documents_revision_field_rules() -> None:
    normalized_skill = " ".join(_read("SKILL.md").split())

    in_place = (
        "Preserve `created`, `version`, and `supersedes` unchanged.",
        "Set `updated` to the current date, `status` to `revised`,",
        "and `source` to `revision`.",
        "append new evidence rather than replacing it",
    )
    superseding = (
        "Its `version` is the prior document's `version` plus one.",
        "Its `supersedes` is the prior document's bare filename,",
        "with no directory component.",
        "its `status` is `draft`, and its `source` is `revision`",
        "setting its `status` to `superseded`",
        "never delete the prior file",
    )
    for guidance in in_place + superseding:
        assert guidance in normalized_skill


def test_skill_documents_contract_region_for_spec_sets() -> None:
    skill = _read("SKILL.md")
    assert "## Contract (normative)" in skill
    assert "<!-- contract:begin <ID> -->" in skill
    assert "<!-- contract:end <ID> -->" in skill
    content_rule = skill[
        skill.index("Use exactly the selected route template's sections") : skill.index(
            "For a confirmed spec set, generate"
        )
    ]
    gate = skill[
        skill.index("### Step 3: Pre-save quality gate") : skill.index(
            "### Step 4: Save the file"
        )
    ]
    for section in (content_rule, gate):
        normalized = " ".join(section.split())
        assert "confirmed spec set" in normalized
        assert "`## Contract (normative)`" in normalized
        assert "immediately after" in normalized
        assert "`## Scope`" in normalized
        assert "before the route's Details section" in normalized
    assert "sole exception to the exact-section rule" in content_rule
    assert "a single-repository spec has no Contract section" in " ".join(gate.split())
    for route in ROUTES:
        assert "## Contract (normative)" not in _read(f"{route}.md")


def test_skill_defines_spec_set_generation_and_verification() -> None:
    skill = (SPEC_ROOT / "SKILL.md").read_text(encoding="utf-8")
    normalized_skill = " ".join(skill.split())

    required_guidance = (
        "two or more specs generated from a single outline",
        "exactly one contract region",
        "kebab-case `[a-z0-9-]`",
        "byte-for-byte, whitespace",
        "Do not create tracking items",
        "Never reconcile or normalize",
        "one tracking item per target repository",
    )
    for guidance in required_guidance:
        assert guidance in normalized_skill


def test_spec_edge_cases_follow_introduced_risk_and_are_non_binding() -> None:
    skill = _read("SKILL.md")

    assert (
        "permissions, empty/null inputs, idempotency, concurrency, error states,"
        " data safety, and rollout risks"
    ) not in " ".join(skill.split())
    assert (
        "List an edge case there only when the specified change introduces that"
        " failure mode" in skill
    )
    for label in SEEDED_EDGE_LABELS:
        assert label not in skill
    assert "non-binding unless promoted to an acceptance criterion" in skill
    for route in ROUTES:
        assert "## Edge Cases and Failure Modes" not in _read(f"{route}.md")


def test_route_guidance_requires_evidence_kinds() -> None:
    skill = _read("SKILL.md")
    assert "group every criterion by its `AC-n` identifier" in skill
    assert (
        "rendering test or journey, automated test, assertion or search, or inspection"
        in skill
    )
    assert "Name the kind of check, not its test design" in skill
    assert "leave proof methods to the delivery workflow" not in skill


def test_route_templates_are_exact_and_old_template_is_absent() -> None:
    expected = {
        "feature": (
            "Summary",
            "Source and Evidence",
            "Scope",
            "Feature Details",
            "Acceptance Criteria",
            "Regression Guards",
            "Evidence Statement",
            "Test and Evidence Plan",
            "Open Questions",
        ),
        "change-set": (
            "Summary",
            "Source and Evidence",
            "Scope",
            "Change-set Details",
            "Acceptance Criteria",
            "Regression Guards",
            "Evidence Statement",
            "Open Questions",
        ),
        "chore": (
            "Summary",
            "Source and Evidence",
            "Scope",
            "Chore Details",
            "Acceptance Criteria",
            "Regression Guards",
            "Implementation Guidance",
            "Open Questions",
        ),
        "spike": (
            "Summary",
            "Source and Evidence",
            "Scope",
            "Questions",
            "Open Questions",
        ),
    }
    legacy_name = "template" + ".md"
    assert not (SPEC_ROOT / legacy_name).exists()
    assert legacy_name not in _read("SKILL.md")
    for route, headings in expected.items():
        text = _read(f"{route}.md")
        assert tuple(re.findall(r"^## (.+)$", text, flags=re.M)) == headings
        assert "### Out of Scope" in text
        if route == "spike":
            assert "Q-1:" in text
            for field in ("indicator:", "informs:", "probe:"):
                assert field in _section(text, "## Questions")
            assert "## Acceptance Criteria" not in text
            assert "## Regression Guards" not in text
        else:
            assert "command: `<command that checks it>`" in _section(
                text, "## Regression Guards"
            )


def test_open_questions_are_final_and_gate_ready() -> None:
    skill = " ".join(_read("SKILL.md").split())
    assert (
        "record every unresolved decision that materially affects implementation"
        in skill
    )
    assert "Write `None` when there is no such decision" in skill
    assert (
        "An item moves to Ready only when its `## Open Questions` section reads `None`"
        in skill
    )
    for route in ROUTES:
        template = _read(f"{route}.md")
        assert re.findall(r"^## .+", template, flags=re.M)[-1] == "## Open Questions"
        assert _section(template, "## Open Questions").strip() == "None"


def test_chore_guidance_holds_settled_design() -> None:
    skill = " ".join(_read("SKILL.md").split())
    assert "settled approach, likely areas touched, and constraints" in skill
    chore = _read("chore.md")
    headings = re.findall(r"^## .+", chore, flags=re.M)
    assert headings[-2:] == ["## Implementation Guidance", "## Open Questions"]
    guidance = _section(chore, "## Implementation Guidance")
    for label in ("Approach:", "Likely areas touched:", "Constraints to keep:"):
        assert label in guidance


@pytest.mark.parametrize("route", ("feature", "change-set", "chore"))
def test_route_criteria_have_numbered_inline_classifications(route: str) -> None:
    template = _read(f"{route}.md")
    criteria = _section(template, "## Acceptance Criteria")
    expected = [
        "AC-1 (new):",
        "AC-2 (changed):",
    ]
    if route != "chore":
        expected.append("AC-3 (new):")
    assert (
        re.findall(r"^- \[ \] (AC-\d+ \((?:new|changed)\):)", criteria, re.M)
        == expected
    )
    skill = _read("SKILL.md")
    assert "Number every criterion in the issue `AC-n` in sequence" in skill
    assert "mark it inline `AC-n (new):` or `AC-n (changed):` for every route" in skill


def test_sponsor_judgement_form_pair_and_route() -> None:
    skill = " ".join(_read("SKILL.md").split())
    form = "— sponsor judgement: <question> — paired with AC-<n>"
    checked_on = "— checked on: <environment>"
    assert form in skill
    assert f"{form} {checked_on}" in skill
    assert "hardware, purchases, push notifications, or a physical device" in skill
    assert "verifier checks only the pair for this form" in skill
    assert "in place of a deciding check" in skill
    assert (
        "a separate criterion whose check decides the part that can be automated"
        in skill
    )
    assert (
        "An item with a sponsor-judged criterion is a Feature or Change-set,"
        " never a Chore" in skill
    )
    for route in ("feature", "change-set"):
        criteria = _section(_read(f"{route}.md"), "## Acceptance Criteria")
        assert f"AC-3 (new): <Outcome only the sponsor can judge> {form}" in criteria
        assert checked_on in criteria
    assert "sponsor judgement:" not in _read("chore.md")
    assert checked_on not in _read("chore.md")


def test_sponsor_judgement_completeness_and_review_contract() -> None:
    skill = " ".join(_read("SKILL.md").split())
    for phrase in (
        "reject an empty or missing question",
        "a missing `paired with AC-<n>` reference",
        "referenced AC exists",
        "differs from the sponsor-judged AC",
        "has an outcome a check can decide",
        "Reject sponsor-judged criteria in Chore specs",
        "records reproduction steps at the checked head",
        "`pending_sponsor`, never `pass`",
        "sponsor judges them at pre-merge review outside the workflow",
        "A verdict is not a regression test",
        "paired criterion is the lasting guard",
    ):
        assert phrase in skill


def test_feature_plan_and_changed_evidence_statement() -> None:
    feature = _read("feature.md")
    change_set = _read("change-set.md")
    plan = _section(feature, "## Test and Evidence Plan")
    assert "AC-<n>:" in plan
    for kind in (
        "rendering test or journey",
        "automated test",
        "assertion or search",
        "inspection",
    ):
        assert kind in plan
    for template in (feature, change_set):
        statement = _section(template, "## Evidence Statement")
        assert "AC-<n> (changed):" in statement
        assert "none exist and a test is added" in statement
        assert "`None` when no criterion is (changed)" in statement


def test_reachability_canonical_fixture_and_routing_rules() -> None:
    skill = " ".join(_read("SKILL.md").split())
    for phrase in (
        "depends on a state the user reaches through an operation",
        "state that real path, including the state and operation",
        "built by the real operation or tied to its output by a passing"
        " conformance test",
        "The fixture is optional",
        "Work that adds behavior is a **Feature**",
        "work that changes or corrects existing behavior is a **Change-set**",
        "a command decides it",
        "Work that both adds and changes behavior is a **Feature**",
        "sponsor chooses to split it at spec time",
        "frontmatter `type` and the title prefix",
    ):
        assert phrase in skill
    assert "**Bug**:" not in skill


def test_chore_criteria_have_deciding_commands() -> None:
    skill = " ".join(_read("SKILL.md").split())
    chore = _section(_read("chore.md"), "## Acceptance Criteria")
    assert "For Chore, each criterion has a deciding command" in skill
    assert chore.count("command: `<deciding command>`") == 2


def test_spec_criteria_stay_in_the_owning_repository_and_verify_outcomes() -> None:
    skill = " ".join(_read("SKILL.md").split())

    required_guidance = (
        "Every criterion must be satisfiable by changes in the spec's own"
        " repository before merge",
        "an outcome that needs another repository's change in that"
        " repository's work item",
        "Do not make updating planning records after merge an acceptance criterion",
        "Cite sponsor decisions and governing-document rules here",
        "Put configuration values under `### In Scope` unless they are"
        " outcomes to verify",
        "a sponsor decision, governing-document rule, or configuration value"
        " a criterion only when it is an outcome to verify",
    )
    for guidance in required_guidance:
        assert guidance in skill


def test_spec_retains_source_and_evidence_and_material_scope() -> None:
    skill = " ".join(_read("SKILL.md").split())

    assert "keep all five `## Source and Evidence` bullets" in skill
    assert (
        "never drop material scope, acceptance criteria, or evidence to shorten one"
        in skill
    )
    assert "never drop material scope, acceptance criteria, edge cases" not in skill


APPROVED_TYPICAL = "About 1,500 words is typical for an average spec"
LENGTH_GUIDANCE = (
    "size the spec to the work it describes",
    APPROVED_TYPICAL + ", not a limit",
    "A small change needs fewer words",
    "shorter is correct for small work",
    "broad or multi-surface work may need more",
    "Never pad a spec to reach a typical length",
    "never drop material scope, acceptance criteria, or evidence to shorten",
    "never justifies skipping the pre-save quality gate or deleting"
    " `## Source and Evidence`"
    " or another section the work needs",
)

# _CAP_TERMS feeds CAP_WORDS (the Length bullet) and BARE_COUNT_CAP (the rest).
# The approved "not a limit" phrase is removed before the bullet check.
_CAP_TERMS = (
    r"ceiling",
    r"max(?:imum)?(?:\s+of)?",
    r"exceed\w*",
    r"limit\w*(?:\s+to)?",
    r"capp?(?:ed|s)?(?:\s+at)?",
    r"at most",
    r"no more than",
    r"under",
    r"below",
    r"over",
    r"fewer than",
    r"less than",
    r"up to",
    r"beyond",
    r"longer than",
    r"within",
)

CAP_WORDS = re.compile(r"\b(" + "|".join(_CAP_TERMS) + r")\b", flags=re.I)
# _NUMBER feeds WORD_COUNTS and BARE_COUNT_CAP. WORD_COUNTS covers digit,
# abbreviated, and representative spelled-out counts followed by "word(s)".
# The bullet's digit check subsumes its numeric matches; WORD_COUNTS also
# catches spelled-out word counts there and numeric word counts in the rest.
_NUMBER = r"\d[\d,]*(?:\.\d+)?\s*k?"
_SPELLED_LEAD = r"(?:one|two|three|four|five|six|seven|eight|nine|ten|twenty|fifty)"
_SPELLED_SCALE = r"(?:hundred|thousand)"
_SPELLED_FIRST = r"(?:" + _SPELLED_LEAD + "|" + _SPELLED_SCALE + r")"
_SPELLED_NUMBER = _SPELLED_FIRST + r"(?:[\s-]+" + _SPELLED_SCALE + r")?"
_SPELLED_LARGE_NUMBER = r"(?:" + _SPELLED_FIRST + r"[\s-]+)?" + _SPELLED_SCALE
WORD_COUNTS = re.compile(
    r"\b(?:" + _NUMBER + "|" + _SPELLED_NUMBER + r")\s+words?\b", re.I
)
# BARE_COUNT_CAP catches a comparative or cap term followed by a digit or
# representative spelled-out count outside the Length bullet. Standalone
# small counts must end a clause, preserving "at most three questions"; counts
# using hundred/thousand may have trailing modifiers. The bullet itself rejects
# any remaining digit and all cap terms.
BARE_COUNT_CAP = re.compile(
    r"\b(?:"
    + "|".join(_CAP_TERMS)
    + r")\s+(?:"
    + _NUMBER
    + r"\b|"
    + _SPELLED_LARGE_NUMBER
    + r"\b|"
    + _SPELLED_NUMBER
    + r"\b(?=\s*(?:[.;:!?]|$)))",
    re.I,
)
_LENGTH_VERBS = re.compile(r"\b(?:shorten\w*|trim\w*)\b", re.I)
_SLUG_TRIMMING = (
    "Generate `<slug>` from the full spec title by: lowercasing; replacing"
    " spaces and punctuation runs with single hyphens; removing characters"
    " except `a-z`, `0-9`, `-`; collapsing repeated hyphens; trimming"
    " leading/trailing hyphens; truncating to ~50 characters at a word boundary."
)


def _length_bullet_and_rest(skill: str) -> tuple[str, str]:
    """Return the Length bullet and the rest of the skill, both normalized.

    The bullet runs from the line starting `- **Length**:` through each
    following indented continuation line. It is empty when no such line exists.
    """
    lines = skill.split("\n")
    starts = [i for i, line in enumerate(lines) if line.startswith("- **Length**:")]
    if not starts:
        return "", " ".join(skill.split())
    start = starts[0]
    end = start + 1
    while end < len(lines) and lines[end][:1].isspace():
        end += 1
    bullet = " ".join(" ".join(lines[start:end]).split())
    rest = " ".join(" ".join(lines[:start] + lines[end:]).split())
    return bullet, rest


def _assert_no_hard_word_cap(skill: str) -> None:
    bullet, rest = _length_bullet_and_rest(skill)
    # Outside the bullet, reject the covered count, length-topic, and
    # shorten/trim forms. Exclude only the existing slug-trimming instruction.
    assert WORD_COUNTS.search(rest) is None
    assert BARE_COUNT_CAP.search(rest) is None
    assert re.search(r"\blength\b|\bword[- ]count\b", rest, re.I) is None
    assert _LENGTH_VERBS.search(rest.replace(_SLUG_TRIMMING, "", 1)) is None
    # Inside the bullet, the approved typical count is the only digit count.
    # Reject other digits, spelled-out word counts, and cap terms without counts.
    without_typical = bullet.replace(APPROVED_TYPICAL, "")
    assert re.search(r"\d", without_typical) is None
    assert WORD_COUNTS.search(without_typical) is None
    assert CAP_WORDS.findall(bullet.replace("not a limit", "")) == []

    # Guards the pre-save gate from regaining a length rule.
    gate_start = skill.index("### Step 3: Pre-save quality gate")
    gate_end = skill.index("### Step 4: Save the file")
    assert gate_start < gate_end
    gate = skill[gate_start:gate_end]
    assert "Before writing any document to disk" in gate
    assert re.search(r"\bwords?\b|\blength\b", gate, re.I) is None
    assert _LENGTH_VERBS.search(gate) is None


def test_spec_skill_has_no_hard_word_cap() -> None:
    _assert_no_hard_word_cap(_read("SKILL.md"))


def _assert_sizes_specs_to_the_work(skill: str) -> None:
    bullet, _ = _length_bullet_and_rest(skill)
    assert bullet, "SKILL.md has no '- **Length**:' bullet"
    for guidance in LENGTH_GUIDANCE:
        assert guidance in bullet


def test_spec_skill_sizes_specs_to_the_work() -> None:
    _assert_sizes_specs_to_the_work(_read("SKILL.md"))


@pytest.mark.parametrize(
    ("location", "change"),
    (
        pytest.param(
            "bullet",
            "Keep specs under the typical length.",
            id="relative_typical_length",
        ),
        pytest.param("bullet", "Keep specs to 1000.", id="bare_numeric_count"),
        pytest.param(
            "bullet", "Keep specs at one thousand words.", id="spelled_out_count"
        ),
        pytest.param("bullet", "Keep specs at 1k words.", id="abbreviated_count"),
        pytest.param(
            "outside", "Keep specs under 1000.", id="outside_bare_numeric_count"
        ),
        pytest.param(
            "outside",
            "Keep specs under one thousand.",
            id="outside_bare_spelled_out_count",
        ),
        pytest.param(
            "outside",
            "Keep specs under one thousand for review.",
            id="outside_spelled_cap_with_modifier",
        ),
        pytest.param(
            "outside",
            "Keep specs under one thousand, even for large work.",
            id="outside_spelled_cap_with_comma",
        ),
        pytest.param(
            "outside", "Trimmed specs are preferred.", id="trimmed_outside_bullet"
        ),
        pytest.param("outside", "Trims long sections.", id="trims_outside_bullet"),
        pytest.param("gate", "Trim the spec to fit.", id="quality_gate_trim"),
        pytest.param("bullet", "Maximum 1,500 words.", id="original_hard_cap"),
        pytest.param("remove", APPROVED_TYPICAL, id="removed_guidance"),
    ),
)
def test_spec_length_mutations(location: str, change: str) -> None:
    skill = _read("SKILL.md")
    if location == "bullet":
        skill = skill.replace("- **Length**:", f"- **Length**: {change}", 1)
    elif location == "outside":
        skill += f"\n{change}\n"
    elif location == "gate":
        skill = skill.replace(
            "### Step 3: Pre-save quality gate",
            f"### Step 3: Pre-save quality gate\n{change}",
            1,
        )
    else:
        assert location == "remove"
        assert change in " ".join(skill.split())
        skill = re.sub(
            r"About 1,500 words is\s+typical for an average spec", "", skill, count=1
        )
    assert skill != _read("SKILL.md")
    with pytest.raises(AssertionError):
        _assert_no_hard_word_cap(skill)
        _assert_sizes_specs_to_the_work(skill)


def test_evidence_statement_defines_superseded_tests() -> None:
    skill = " ".join(_read("SKILL.md").split())
    assert (
        "each `(changed)` criterion supersedes. A superseded test is an existing test "
        "that the change deletes, or whose assertion becomes false for its existing "
        "input. An existing test the change edits so that it still holds for its "
        "existing input is a modified test, not a superseded one. Do not list "
        "modified tests."
    ) in skill


@pytest.mark.parametrize("route", ("feature", "change-set"))
def test_evidence_template_defines_superseded_tests(route: str) -> None:
    statement = " ".join(
        _section(_read(f"{route}.md"), "## Evidence Statement").split()
    )
    assert (
        "Existing tests or journeys superseded by this criterion "
        "(deleted, or whose assertion becomes false for its existing input)"
    ) in statement
