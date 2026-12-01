#!/usr/bin/env python3
"""Read-only metadata and report-integrity checks for the HOST-005 campaign.

Only actually spawned workers belong in the ledger, including running entries.
This validator cannot attest actual spawning or execution; the coordinator must
check the agent tool record. It never creates rows, reports, or replacement hashes.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
from pathlib import Path, PurePosixPath
import re
import stat
import sys

ROOT = Path(__file__).resolve().parents[1]
LEDGER = "project/prealpha-campaign-20261201.json"
CAMPAIGN = "prealpha-20261201"
REPORTS = f"docs/agents/{CAMPAIGN}"
REQUESTED_AGENTS = 100
MAX_CONCURRENT_WORKERS = 3
MAX_LEDGER_BYTES = 1024 * 1024
MAX_REPORT_BYTES = 4 * 1024 * 1024
LIMITATION = (
    "Metadata and report bytes only; cannot attest actual agent spawning or execution, "
    "work acceptance, or physical fidelity. The coordinator must verify the agent tool record."
)


def checked_path(root: Path, relative: str) -> Path:
    """Require a canonical root-relative POSIX path with no symlink components."""
    if type(relative) is not str:
        raise ValueError("path must be a string")
    parts = PurePosixPath(relative)
    if (not relative or not parts.parts or parts.is_absolute() or
            parts.as_posix() != relative or ".." in parts.parts or
            "\\" in relative or ":" in relative or
            any(ord(character) < 32 or ord(character) == 127 for character in relative)):
        raise ValueError(f"unsafe path: {relative!r}")
    path = root
    for index, part in enumerate(parts.parts):
        path /= part
        if path.is_symlink():
            raise ValueError(f"symlink path component: {relative}")
        if index < len(parts.parts) - 1 and path.exists() and not path.is_dir():
            raise ValueError(f"non-directory path component: {relative}")
    return path


def read_regular(root: Path, relative: str, limit: int) -> bytes:
    """Use the development-wave validator's bounded regular-file read pattern."""
    path = checked_path(root, relative)
    if not path.is_file():
        raise ValueError(f"missing regular file: {relative}")
    flags = os.O_RDONLY | getattr(os, "O_BINARY", 0) | getattr(os, "O_NOFOLLOW", 0)
    flags |= getattr(os, "O_NONBLOCK", 0)
    descriptor = os.open(path, flags)
    with os.fdopen(descriptor, "rb") as source:
        before = os.fstat(source.fileno())
        if not stat.S_ISREG(before.st_mode):
            raise ValueError(f"not a regular file: {relative}")
        if before.st_size > limit:
            raise ValueError(f"file exceeds {limit}-byte limit: {relative}")
        content = source.read(limit + 1)
        after = os.fstat(source.fileno())
    if len(content) > limit:
        raise ValueError(f"file exceeds {limit}-byte limit: {relative}")
    if (before.st_size != len(content) or before.st_size != after.st_size or
            before.st_mtime_ns != after.st_mtime_ns):
        raise ValueError(f"file changed while reading: {relative}")
    checked_path(root, relative)
    return content


def strict_json(content: bytes) -> object:
    """Reject duplicate keys and nonfinite values, including float overflow."""
    def unique_object(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError(f"duplicate JSON key: {key}")
            result[key] = value
        return result

    def invalid_number(value):
        raise ValueError(f"nonfinite JSON number: {value}")

    def finite_float(value):
        number = float(value)
        if not math.isfinite(number):
            invalid_number(value)
        return number

    return json.loads(content.decode("utf-8"), object_pairs_hook=unique_object,
                      parse_constant=invalid_number, parse_float=finite_float)


def validate(root: Path, ledger: str = LEDGER, require_complete: bool = False) -> dict:
    """Validate an actual-agent ledger and completed report hashes without writing."""
    root = root.resolve(strict=True)
    if not root.is_dir():
        raise ValueError("root is not a directory")
    data = strict_json(read_regular(root, ledger, MAX_LEDGER_BYTES))
    fields = {"schema_version", "campaign_id", "task_id", "requested_agents",
              "max_concurrent_workers", "starting_commit", "agents"}
    if type(data) is not dict or set(data) != fields:
        raise ValueError("invalid pre-alpha campaign fields")
    for key, value in (("schema_version", 1), ("requested_agents", REQUESTED_AGENTS),
                       ("max_concurrent_workers", MAX_CONCURRENT_WORKERS)):
        if type(data[key]) is not int or data[key] != value:
            raise ValueError(f"invalid {key}: expected integer {value}")
    if data["campaign_id"] != CAMPAIGN or data["task_id"] != "HOST-005":
        raise ValueError("incorrect campaign_id or task_id")
    if (type(data["starting_commit"]) is not str or
            not re.fullmatch(r"[0-9a-f]{40}", data["starting_commit"])):
        raise ValueError("starting_commit must be 40 lowercase hexadecimal characters")
    records = data["agents"]
    if type(records) is not list or len(records) > REQUESTED_AGENTS:
        raise ValueError("agents must be a list of at most 100 actual workers")
    agent_fields = {"number", "agent_name", "scope", "status", "report", "report_sha256"}
    names, reports = set(), set()
    completed = 0
    for expected_number, record in enumerate(records, 1):
        if type(record) is not dict or set(record) != agent_fields:
            raise ValueError(f"agent {expected_number}: invalid agent fields")
        number = record["number"]
        if type(number) is not int or number != expected_number:
            raise ValueError("agent numbers must be unique and ordered contiguously from 1 through 100")
        name = record["agent_name"]
        if type(name) is not str:
            raise ValueError(f"agent {number}: agent_name must be a string")
        if name in names:
            raise ValueError(f"agent {number}: duplicate agent_name")
        if not re.fullmatch(rf"/root/a{number:03d}_[a-z0-9_]+", name):
            raise ValueError(f"agent {number}: incorrect agent_name prefix or slug")
        names.add(name)
        if type(record["scope"]) is not str or not record["scope"].strip():
            raise ValueError(f"agent {number}: scope must be a nonempty string")
        status = record["status"]
        if type(status) is not str or status not in ("running", "completed"):
            raise ValueError(f"agent {number}: status must be running or completed")
        report = record["report"]
        if type(report) is not str:
            raise ValueError(f"agent {number}: report path must be a string")
        if report in reports:
            raise ValueError(f"agent {number}: duplicate report path")
        pattern = rf"{REPORTS}/{number:03d}-[a-z0-9]+(?:-[a-z0-9]+)*\.md"
        if not re.fullmatch(pattern, report):
            raise ValueError(f"agent {number}: incorrect report path")
        path = checked_path(root, report)
        if path.exists() and not path.is_file():
            raise ValueError(f"agent {number}: report path is not a regular file")
        reports.add(report)
        digest = record["report_sha256"]
        if status == "running":
            if digest is not None:
                raise ValueError(f"agent {number}: running report_sha256 must be null")
        else:
            if type(digest) is not str or not re.fullmatch(r"[0-9a-f]{64}", digest):
                raise ValueError(f"agent {number}: invalid completed report_sha256")
            content = read_regular(root, report, MAX_REPORT_BYTES)
            if hashlib.sha256(content).hexdigest() != digest:
                raise ValueError(f"agent {number}: completed report SHA256 mismatch")
            completed += 1
    running = len(records) - completed
    if running > MAX_CONCURRENT_WORKERS:
        raise ValueError("running worker count exceeds max_concurrent_workers (3)")
    if require_complete and completed != REQUESTED_AGENTS:
        raise ValueError("campaign not complete: require exactly 100 completed reports")
    return {"schema_version": 1, "campaign_id": CAMPAIGN, "task_id": "HOST-005",
            "status": "complete" if completed == REQUESTED_AGENTS else "in_progress",
            "requested_agents": REQUESTED_AGENTS, "recorded_agents": len(records),
            "completed_agents": completed, "running_agents": running,
            "max_concurrent_workers": MAX_CONCURRENT_WORKERS,
            "starting_commit": data["starting_commit"], "limitation": LIMITATION}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT,
                        help="repository root (default: this tool's repository)")
    parser.add_argument("--ledger", default=LEDGER,
                        help="canonical repository-relative path to the campaign ledger")
    parser.add_argument("--require-complete", action="store_true",
                        help="require all 100 actual workers and their unchanged completed reports")
    parser.add_argument("--json", action="store_true", help="print the validation summary as JSON")
    args = parser.parse_args(argv)
    try:
        result = validate(args.root, args.ledger, args.require_complete)
    except (OSError, ValueError, RecursionError) as exc:
        print(f"Pre-alpha campaign error: {exc}", file=sys.stderr)
        return 1
    if args.json:
        print(json.dumps(result, indent=2, allow_nan=False))
    else:
        print(f"Pre-alpha campaign metadata valid: {result['recorded_agents']}/100 recorded agents; "
              f"{result['completed_agents']}/100 completed reports; {result['running_agents']} running.")
        print(LIMITATION)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
