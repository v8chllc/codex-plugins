#!/usr/bin/env python3
"""Validate shared memory files."""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any

MEMORY_TYPES = ("entity", "decision", "error", "preference", "todo")
REQUIRED_FIELDS = {
    "entity": ("Entity", "Type", "Location", "Purpose", "Dependencies"),
    "decision": ("Decision", "Date", "Rationale"),
    "error": ("Symptom", "Root cause", "Fix", "Status"),
    "preference": ("Preference", "Scope"),
    "todo": ("Todo", "Source", "Status", "Next action", "Created"),
}
JOURNAL_NAME_RE = re.compile(r"^\d{4}-\d{2}-\d{2}\.md$")
JOURNAL_BLOCK_RE = re.compile(r"<!--\s*remember-journal(?P<body>.*?)-->", re.DOTALL)
SEGMENT_VERSION = 3
SEGMENT_PLATFORMS = frozenset({"claude", "codex"})
SEGMENT_KINDS = frozenset({"stop", "session-end"})
SEGMENT_FIELDS = frozenset(
    {
        "version",
        "platform",
        "kind",
        "key",
        "project_root",
        "session_id",
        "captured_at",
        "text",
        "reason",
        "transcript_path",
        "summarized_at",
        "summary_path",
    }
)
SEGMENT_TIMESTAMP_RE = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}\.\d{6}Z$")
MARKER_RE = re.compile(r"<!--\s*(?P<kind>[a-z][a-z-]*)\s*-->")
HEADING_RE = re.compile(r"^##\s+(?P<section>[A-Za-z][A-Za-z -]*)\s*$", re.MULTILINE)


@dataclass(frozen=True)
class Issue:
    severity: str
    code: str
    path: str
    message: str
    suggested_fix: str | None = None

    def as_dict(self) -> dict[str, str]:
        data = {
            "severity": self.severity,
            "code": self.code,
            "path": self.path,
            "message": self.message,
        }
        if self.suggested_fix:
            data["suggested_fix"] = self.suggested_fix
        return data


def add_issue(
    issues: list[Issue],
    severity: str,
    code: str,
    path: Path | str,
    message: str,
    suggested_fix: str | None = None,
) -> None:
    issues.append(
        Issue(
            severity=severity,
            code=code,
            path=str(path),
            message=message,
            suggested_fix=suggested_fix,
        )
    )


def parse_fields(block: str) -> dict[str, str]:
    fields: dict[str, str] = {}
    for line in block.splitlines():
        if ":" not in line:
            continue
        key, value = line.split(":", 1)
        fields[key.strip()] = value.strip()
    return fields


def memory_entries(text: str) -> list[tuple[str, str]]:
    matches = list(MARKER_RE.finditer(text))
    entries: list[tuple[str, str]] = []
    for index, match in enumerate(matches):
        start = match.end()
        end = matches[index + 1].start() if index + 1 < len(matches) else len(text)
        entries.append((match.group("kind"), text[start:end]))
    return entries


def validate_memory_file(root: Path, issues: list[Issue]) -> None:
    memory_path = root / ".remember" / "MEMORY.md"
    journal_dir = root / ".remember" / "memory"
    if not memory_path.exists():
        add_issue(
            issues,
            "error",
            "memory_file_missing",
            memory_path,
            "Memory is not initialized; .remember/MEMORY.md is missing.",
            "Run $remember setup before validating or writing memory.",
        )
        return
    if not journal_dir.exists():
        add_issue(
            issues,
            "error",
            "journal_dir_missing",
            journal_dir,
            "Memory is partially initialized; .remember/memory/ is missing.",
            "Run $remember setup to create the journal lane.",
        )

    text = memory_path.read_text(encoding="utf-8")
    sections = {
        match.group("section").strip().lower() for match in HEADING_RE.finditer(text)
    }
    for memory_type in MEMORY_TYPES:
        if memory_type not in sections:
            add_issue(
                issues,
                "error",
                "memory_section_missing",
                memory_path,
                f"Missing required section ## {memory_type}.",
                f"Add a ## {memory_type} section to .remember/MEMORY.md.",
            )

    for kind, block in memory_entries(text):
        if kind not in MEMORY_TYPES:
            add_issue(
                issues,
                "error",
                "unknown_memory_marker",
                memory_path,
                f"Unknown memory entry marker <!-- {kind} -->.",
                f"Use one of: {', '.join(MEMORY_TYPES)}.",
            )
            continue
        fields = parse_fields(block)
        for required in REQUIRED_FIELDS[kind]:
            if not fields.get(required):
                add_issue(
                    issues,
                    "error",
                    "required_field_missing",
                    memory_path,
                    f"{kind} entry is missing required field {required}.",
                    f"Add {required}: <value> to the {kind} entry.",
                )


def validate_journals(root: Path, issues: list[Issue]) -> None:
    journal_dir = root / ".remember" / "memory"
    if not journal_dir.exists():
        return
    for path in sorted(p for p in journal_dir.iterdir() if p.is_file()):
        if path.suffix != ".md":
            continue
        if not JOURNAL_NAME_RE.match(path.name):
            add_issue(
                issues,
                "error",
                "bad_journal_filename",
                path,
                "Journal filename must use YYYY-MM-DD.md.",
                "Rename the journal file to a local-date name like 2026-07-03.md.",
            )
        text = path.read_text(encoding="utf-8")
        blocks = list(JOURNAL_BLOCK_RE.finditer(text))
        if text.strip() and not blocks:
            add_issue(
                issues,
                "error",
                "journal_metadata_missing",
                path,
                "Journal file has content but no remember-journal metadata block.",
                "Add a <!-- remember-journal ... --> block before each session entry.",
            )
            continue
        for block in blocks:
            fields = parse_fields(block.group("body"))
            for required in (
                "source",
                "kind",
                "session_hash",
                "captured_at",
                "window_start",
                "window_end",
            ):
                if not fields.get(required):
                    add_issue(
                        issues,
                        "error",
                        "journal_metadata_field_missing",
                        path,
                        f"remember-journal block is missing {required}.",
                        f"Add {required}: <value> to the metadata block.",
                    )
            if fields.get("kind") and fields["kind"] != "session":
                add_issue(
                    issues,
                    "error",
                    "journal_kind_invalid",
                    path,
                    "remember-journal kind must be session.",
                    "Set kind: session in the metadata block.",
                )


def validate_turn_segments(root: Path, issues: list[Issue]) -> None:
    """Validate the shared `version: 3` lifecycle-segment store.

    The store at `.remember/turns/` is flat and holds one JSON record per file.
    There is no v1 or v2 reader; legacy leftovers are reported as invalid files
    rather than parsed.
    """
    segment_dir = root / ".remember" / "turns"
    if not segment_dir.exists():
        return
    for path in sorted(p for p in segment_dir.iterdir() if p.is_file()):
        if path.suffix != ".json":
            add_issue(
                issues,
                "error",
                "turn_segment_extension_invalid",
                path,
                "Lifecycle segments must be version 3 JSON files.",
                "Remove the legacy or non-JSON file from .remember/turns/.",
            )
            continue
        try:
            record = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            add_issue(
                issues,
                "error",
                "turn_segment_unreadable",
                path,
                "Lifecycle segment is not readable JSON.",
                "Remove the corrupt segment file.",
            )
            continue
        validate_turn_segment_record(root, path, record, issues)


def validate_turn_segment_record(
    root: Path, path: Path, record: Any, issues: list[Issue]
) -> None:
    if not isinstance(record, dict):
        add_issue(
            issues,
            "error",
            "turn_segment_not_object",
            path,
            "Lifecycle segment must be a JSON object.",
            "Remove the malformed segment file.",
        )
        return

    keys = set(record)
    missing = sorted(SEGMENT_FIELDS - keys)
    unknown = sorted(keys - SEGMENT_FIELDS)
    for field in missing:
        add_issue(
            issues,
            "error",
            "turn_segment_field_missing",
            path,
            f"Lifecycle segment is missing {field}.",
            f"Add an explicit {field} value; nullable fields use null.",
        )
    for field in unknown:
        add_issue(
            issues,
            "error",
            "turn_segment_field_unknown",
            path,
            f"Lifecycle segment carries unknown field {field}.",
            "Remove the field; the v3 record has exactly twelve keys.",
        )
    if missing or unknown:
        return

    if record["version"] != SEGMENT_VERSION:
        add_issue(
            issues,
            "error",
            "turn_segment_version_invalid",
            path,
            "Lifecycle segment version must be 3.",
            "Legacy v1 and v2 segments are unsupported; remove them.",
        )
    platform = record["platform"]
    if platform not in SEGMENT_PLATFORMS:
        add_issue(
            issues,
            "error",
            "turn_segment_platform_invalid",
            path,
            "Lifecycle segment platform must be claude or codex.",
            "Set platform to the toolchain that captured the segment.",
        )
    kind = record["kind"]
    if kind not in SEGMENT_KINDS:
        add_issue(
            issues,
            "error",
            "turn_segment_kind_invalid",
            path,
            "Lifecycle segment kind must be stop or session-end.",
            "Set kind to the lifecycle event that created the segment.",
        )
    for field in ("key", "session_id"):
        if not isinstance(record[field], str) or not record[field]:
            add_issue(
                issues,
                "error",
                "turn_segment_field_empty",
                path,
                f"Lifecycle segment {field} must be a non-empty string.",
                f"Set {field} to the capturing toolchain's value.",
            )
    if (
        platform in SEGMENT_PLATFORMS
        and kind in SEGMENT_KINDS
        and isinstance(record["key"], str)
        and record["key"]
        and path.name != f"{platform}-{kind}-{record['key']}.json"
    ):
        add_issue(
            issues,
            "error",
            "turn_segment_filename_mismatch",
            path,
            "Lifecycle segment filename must be {platform}-{kind}-{key}.json.",
            "Rename the file to match its record fields.",
        )
    if record["project_root"] != str(root):
        add_issue(
            issues,
            "error",
            "turn_segment_project_root_invalid",
            path,
            "Lifecycle segment project_root must be this workspace root.",
            "Remove segments captured for a different workspace.",
        )
    if not isinstance(record["captured_at"], str) or not SEGMENT_TIMESTAMP_RE.match(
        record["captured_at"]
    ):
        add_issue(
            issues,
            "error",
            "turn_segment_timestamp_invalid",
            path,
            "captured_at must use YYYY-MM-DDTHH:MM:SS.ffffffZ.",
            "Rewrite the timestamp with six-digit microseconds and a Z suffix.",
        )
    if not isinstance(record["text"], str):
        add_issue(
            issues,
            "error",
            "turn_segment_text_invalid",
            path,
            'Lifecycle segment text must be a string; use "" when empty.',
            "Replace a null text value with an empty string.",
        )
    reason = record["reason"]
    if kind == "stop" and reason is not None:
        add_issue(
            issues,
            "error",
            "turn_segment_reason_invalid",
            path,
            "reason must be null for stop segments.",
            "Set reason to null on stop segments.",
        )
    if kind == "session-end" and (not isinstance(reason, str) or not reason):
        add_issue(
            issues,
            "error",
            "turn_segment_reason_invalid",
            path,
            "reason must be a non-empty string for session-end segments.",
            "Set reason to the terminal event reason.",
        )
    if record["transcript_path"] is not None and not isinstance(
        record["transcript_path"], str
    ):
        add_issue(
            issues,
            "error",
            "turn_segment_transcript_path_invalid",
            path,
            "transcript_path must be a string or null.",
            "Set transcript_path to an absolute path or null.",
        )

    stamped = record["summarized_at"]
    summary = record["summary_path"]
    if (stamped is None) != (summary is None):
        add_issue(
            issues,
            "error",
            "turn_segment_summary_checkpoint_incomplete",
            path,
            "summarized_at and summary_path must be set or cleared together.",
            "Restore both checkpoint fields or set both to null.",
        )
        return
    if stamped is None:
        return
    if not isinstance(stamped, str) or not SEGMENT_TIMESTAMP_RE.match(stamped):
        add_issue(
            issues,
            "error",
            "turn_segment_timestamp_invalid",
            path,
            "summarized_at must use YYYY-MM-DDTHH:MM:SS.ffffffZ.",
            "Rewrite the timestamp with six-digit microseconds and a Z suffix.",
        )
    if not isinstance(summary, str) or Path(summary).is_absolute():
        add_issue(
            issues,
            "error",
            "turn_segment_summary_path_invalid",
            path,
            "summary_path must be relative to the workspace root.",
            "Use a path such as .remember/memory/YYYY-MM-DD.md.",
        )
        return
    memory = (root / ".remember" / "memory").resolve()
    if (root / summary).resolve().parent != memory:
        add_issue(
            issues,
            "error",
            "turn_segment_summary_path_invalid",
            path,
            "summary_path must resolve inside .remember/memory/.",
            "Use a path such as .remember/memory/YYYY-MM-DD.md.",
        )


def result_payload(issues: list[Issue]) -> dict[str, Any]:
    errors = sum(1 for issue in issues if issue.severity == "error")
    warnings = sum(1 for issue in issues if issue.severity == "warning")
    return {
        "status": "fail" if errors else "pass",
        "counts": {
            "errors": errors,
            "warnings": warnings,
            "issues": len(issues),
        },
        "issues": [issue.as_dict() for issue in issues],
    }


def render_human(payload: dict[str, Any]) -> str:
    counts = payload["counts"]
    lines = [
        f"Remember validation: {payload['status']}",
        (
            f"Errors: {counts['errors']}; warnings: {counts['warnings']}; "
            f"issues: {counts['issues']}"
        ),
    ]
    if payload["issues"]:
        lines.append("")
        lines.append("Issues:")
        for issue in payload["issues"]:
            lines.append(
                f"- [{issue['severity']}] {issue['code']} ({issue['path']}): "
                f"{issue['message']}"
            )
            if "suggested_fix" in issue:
                lines.append(f"  Fix: {issue['suggested_fix']}")
    return "\n".join(lines)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path.cwd(), help="Project root")
    parser.add_argument(
        "--json", action="store_true", help="Emit machine-readable JSON"
    )
    parser.add_argument(
        "--toolchain",
        choices=("codex", "claude"),
        default="codex",
        help="Accepted for compatibility with existing callers",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    root = args.root.resolve()
    issues: list[Issue] = []
    validate_memory_file(root, issues)
    validate_journals(root, issues)
    validate_turn_segments(root, issues)
    payload = result_payload(issues)
    if args.json:
        print(json.dumps(payload, indent=2, sort_keys=True))
    else:
        print(render_human(payload))
    return 1 if payload["status"] == "fail" else 0


if __name__ == "__main__":
    sys.exit(main())
