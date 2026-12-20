#!/usr/bin/env python3
"""Report high-churn files and temporal co-change pairs from Git history."""

from __future__ import annotations

import argparse
import itertools
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

COMMIT_SPLIT_RE = re.compile(rb"\x00{2,}")


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Analyze Git history for high-churn files and temporal co-change pairs."
    )
    parser.add_argument(
        "--path",
        default=".",
        help="Repository or subdirectory path to analyze (default: current directory).",
    )
    parser.add_argument(
        "--limit",
        type=int,
        default=15,
        help="Maximum number of churn files and co-change pairs to print (default: 15).",
    )
    parser.add_argument(
        "--since",
        default=None,
        help="Limit history to commits after a date/period (passed to git log --since).",
    )
    parser.add_argument(
        "--max-commit-files",
        type=int,
        default=30,
        help="Skip commits touching more than this many files (default: 30).",
    )
    return parser.parse_args(argv)


def resolve_repo_and_prefix(target_path: Path) -> tuple[Path, str]:
    git_dir = target_path if target_path.is_dir() else target_path.parent
    proc = subprocess.run(
        ["git", "-C", str(git_dir), "rev-parse", "--show-toplevel"],
        capture_output=True,
        text=True,
        check=False,
    )
    if proc.returncode != 0:
        stderr = proc.stderr.strip()
        raise RuntimeError(stderr or f"git rev-parse failed with exit code {proc.returncode}")

    repo_root = Path(proc.stdout.rstrip("\r\n")).resolve()
    rel = target_path.resolve().relative_to(repo_root)
    prefix = "" if str(rel) == "." else rel.as_posix()
    return repo_root, prefix


def run_git_log(repo_root: Path, since: str | None) -> bytes:
    cmd = [
        "git",
        "-C",
        str(repo_root),
        "log",
        "-z",
        "--name-only",
        "--pretty=format:%x00%H",
    ]
    if since:
        cmd.append(f"--since={since}")

    proc = subprocess.run(cmd, capture_output=True, check=False)
    if proc.returncode != 0:
        stderr = proc.stderr.decode("utf-8", errors="replace").strip()
        if "does not have any commits yet" in stderr:
            return b""
        raise RuntimeError(stderr or f"git log failed with exit code {proc.returncode}")
    return proc.stdout


def matches_prefix(file_path: str, prefix: str) -> bool:
    if not prefix:
        return True
    return file_path == prefix or file_path.startswith(prefix + "/")


def analyze_history(
    log_output: bytes, max_commit_files: int, subtree_prefix: str = ""
) -> tuple[int, int, Counter[str], Counter[tuple[str, str]]]:
    commits_analyzed = 0
    commits_skipped = 0
    file_churn: Counter[str] = Counter()
    pair_counts: Counter[tuple[str, str]] = Counter()

    if not log_output:
        return commits_analyzed, commits_skipped, file_churn, pair_counts

    for raw_commit in COMMIT_SPLIT_RE.split(log_output):
        record = raw_commit.lstrip(b"\x00")
        if not record or b"\n" not in record:
            continue

        _, files_blob = record.split(b"\n", 1)
        all_files = {
            part.decode("utf-8", errors="surrogateescape")
            for part in files_blob.split(b"\x00")
            if part
        }
        if not all_files:
            continue

        scoped_files = sorted(f for f in all_files if matches_prefix(f, subtree_prefix))
        if not scoped_files:
            continue

        if len(all_files) > max_commit_files:
            commits_skipped += 1
            continue

        commits_analyzed += 1
        for file_path in scoped_files:
            file_churn[file_path] += 1
        for pair in itertools.combinations(scoped_files, 2):
            pair_counts[pair] += 1

    return commits_analyzed, commits_skipped, file_churn, pair_counts


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    if args.limit < 1:
        print("ERROR: --limit must be >= 1", file=sys.stderr)
        return 1
    if args.max_commit_files < 1:
        print("ERROR: --max-commit-files must be >= 1", file=sys.stderr)
        return 1

    target_path = Path(args.path).resolve()
    if not target_path.exists():
        print(f"ERROR: path does not exist: {target_path}", file=sys.stderr)
        return 1

    try:
        repo_root, subtree_prefix = resolve_repo_and_prefix(target_path)
        log_output = run_git_log(repo_root, args.since)
    except RuntimeError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    analyzed, skipped, file_churn, pair_counts = analyze_history(
        log_output, args.max_commit_files, subtree_prefix
    )

    print(
        f"Path: {target_path}\n"
        f"Commits analyzed: {analyzed} "
        f"(skipped {skipped} commit(s) with >{args.max_commit_files} files)\n"
    )

    print(f"Top {args.limit} High-Churn Files:")
    if not file_churn:
        print("  (none)")
    else:
        for file_path, count in file_churn.most_common(args.limit):
            print(f"  {count:>4}  {file_path}")

    print(f"\nTop {args.limit} Temporal Co-Change Pairs:")
    if not pair_counts:
        print("  (none)")
    else:
        for (file_a, file_b), count in pair_counts.most_common(args.limit):
            print(f"  {count:>4}  {file_a}  <->  {file_b}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
