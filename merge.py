"""
Bitwarden CSV Deduplicator / Merger

Duplicate detection key: type + login_uri + login_username + login_password
If duplicates exist, prefer the entry whose name does NOT contain an email address.
Only one entry survives per duplicate group.

Usage:
  python merge.py <input.csv>
  python merge.py <input.csv> <output.csv>

An existing output file is NEVER overwritten (_1, _2, ... suffix added if needed).
"""

import csv
import os
import re
import sys

BITWARDEN_FIELDS = [
    "folder", "favorite", "type", "name", "notes",
    "fields", "reprompt", "login_uri", "login_username",
    "login_password", "login_totp",
]

EMAIL_RE = re.compile(r"[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}")


def safe_output_path(desired: str) -> str:
    if not os.path.exists(desired):
        return desired
    base, ext = os.path.splitext(desired)
    counter = 1
    while True:
        candidate = f"{base}_{counter}{ext}"
        if not os.path.exists(candidate):
            return candidate
        counter += 1


def dedup_key(row: dict) -> tuple:
    """Duplicate identity: type + uri + username + password (all lowercased & stripped)."""
    return (
        row.get("type", "").strip().lower(),
        row.get("login_uri", "").strip().lower(),
        row.get("login_username", "").strip().lower(),
        row.get("login_password", "").strip(),
    )


def has_email_in_name(row: dict) -> bool:
    return bool(EMAIL_RE.search(row.get("name", "")))


def pick_winner(entries: list) -> dict:
    """
    From a group of duplicates pick the best entry:
    - Prefer entries whose name does NOT contain an email.
    - If all or none have emails, pick the first one.
    """
    without_email = [e for e in entries if not has_email_in_name(e)]
    return without_email[0] if without_email else entries[0]


def merge(input_path: str, output_path: str) -> tuple[int, int]:
    """Returns (original_count, written_count)."""
    rows = []
    with open(input_path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            rows.append(row)

    # Group rows by dedup key, preserving first-seen order
    groups: dict[tuple, list] = {}
    for row in rows:
        key = dedup_key(row)
        groups.setdefault(key, []).append(row)

    winners = [pick_winner(group) for group in groups.values()]

    with open(output_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=BITWARDEN_FIELDS, extrasaction="ignore")
        writer.writeheader()
        for row in winners:
            writer.writerow(row)

    return len(rows), len(winners)


def main():
    if len(sys.argv) < 2 or len(sys.argv) > 3:
        print("Usage: python merge.py <input.csv> [output.csv]")
        sys.exit(1)

    input_path = sys.argv[1]

    if len(sys.argv) == 3:
        desired_output = sys.argv[2]
    else:
        base, _ = os.path.splitext(os.path.basename(input_path))
        desired_output = f"{base}_merged.csv"

    output_path = safe_output_path(desired_output)
    if output_path != desired_output:
        print(f"Warning: '{desired_output}' already exists — saving to '{output_path}' instead.")

    try:
        original, written = merge(input_path, output_path)
        removed = original - written
        print(f"Done: {original} entries -> {written} kept, {removed} duplicate(s) removed -> {output_path}")
    except FileNotFoundError:
        print(f"Error: file not found: {input_path}")
        sys.exit(1)
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
    