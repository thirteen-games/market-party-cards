#!/usr/bin/env python3
"""Refresh all three bundled data files for the market-party-cards skill.

Sources (all publicly reachable, no auth needed):
  - novadex        <- https://novadex.azurewebsites.net/data/cardData.json
  - tidy list      <- https://raw.githubusercontent.com/thirteen-games/Balance-Change-Tool/main/cards.json
  - rich reference <- (private / not on the public web) skipped when unreachable

For each file, prints a short diff summary so you can see what changed.

Usage:
    python3 scripts/refresh_data.py
"""
import json
import sys
import urllib.request
import urllib.error
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
DATA = HERE / "data"

SOURCES = [
    ("cardData.json",           "https://novadex.azurewebsites.net/data/cardData.json"),
    ("cards.json",              "https://raw.githubusercontent.com/thirteen-games/Balance-Change-Tool/main/cards.json"),
    # card-data-reference.json isn't published on the public web; teammates
    # who need a fresh copy can grab it from the Daily-Challenge-Tool repo.
]


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "market-party-cards-skill/1.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read()


def summarize(entries):
    if isinstance(entries, list):
        names = {c.get("name") for c in entries if isinstance(c, dict) and c.get("name")}
        return len(names), len(entries)
    return None, None


def refresh_one(filename, url):
    dest = DATA / filename
    print(f"\n=== {filename} ===")
    print(f"  source: {url}")
    try:
        raw = fetch(url)
    except (urllib.error.URLError, TimeoutError) as e:
        print(f"  fetch failed: {e}. Existing file left untouched.")
        return False

    new = json.loads(raw)
    old = json.load(open(dest)) if dest.exists() else []
    o_n, o_v = summarize(old)
    n_n, n_v = summarize(new)

    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(raw)

    print(f"  cached to {dest}")
    if o_n is not None:
        print(f"  unique cards: {o_n} -> {n_n}   rows: {o_v} -> {n_v}")
    else:
        print(f"  unique cards: {n_n}   rows: {n_v}   (no prior cache)")

    # Report card-name-level diff
    if isinstance(old, list) and isinstance(new, list):
        old_names = {c.get("name") for c in old if isinstance(c, dict)}
        new_names = {c.get("name") for c in new if isinstance(c, dict)}
        added   = sorted(new_names - old_names)
        removed = sorted(old_names - new_names)
        if added:
            print(f"  cards added ({len(added)}): {', '.join(added)}")
        if removed:
            print(f"  cards removed ({len(removed)}): {', '.join(removed)}")
        if not added and not removed and o_v is not None and o_v != n_v:
            print(f"  {n_v - o_v} new version rows added (balance changes to existing cards).")
    return True


def main():
    print(f"Skill dir: {HERE}")
    ok = 0
    for name, url in SOURCES:
        if refresh_one(name, url):
            ok += 1
    print(f"\n{ok}/{len(SOURCES)} sources refreshed successfully.")


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"error: {e}", file=sys.stderr)
        sys.exit(1)
