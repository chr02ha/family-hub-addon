#!/usr/bin/env python3
"""Synchronize the add-on version and changelog from stable Family Hub releases."""
from __future__ import annotations

import json
import os
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any


API = "https://api.github.com/repos/chr02ha/family-hub"
ROOT = Path(__file__).resolve().parents[1]
VERSION_RE = re.compile(r"v(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\Z")


def parse_stable_version(tag: str) -> tuple[int, int, int] | None:
    match = VERSION_RE.fullmatch(tag)
    return tuple(map(int, match.groups())) if match else None


def latest_stable_version(tags: list[dict[str, Any]], current: str) -> str:
    current_key = parse_stable_version(f"v{current}")
    if current_key is None:
        raise ValueError(f"Current add-on version is not stable semver: {current!r}")
    candidates = [
        (version, item["name"][1:])
        for item in tags
        if isinstance(item, dict)
        and isinstance(item.get("name"), str)
        and (version := parse_stable_version(item["name"])) is not None
    ]
    if not candidates:
        raise ValueError("No stable vMAJOR.MINOR.PATCH tags found")
    latest_key, latest = max(candidates)
    return latest if latest_key > current_key else current


def update_config_version(config: str, version: str) -> str:
    if parse_stable_version(f"v{version}") is None:
        raise ValueError(f"Refusing invalid stable version: {version!r}")
    pattern = r"(?m)^(version:\s*)[\"']?[^\r\n]+$"
    if len(re.findall(r"(?m)^version:", config)) != 1:
        raise ValueError("Expected exactly one top-level version field in family_hub/config.yaml")
    updated, count = re.subn(
        pattern,
        lambda match: f'{match.group(1)}"{version}"',
        config,
        count=1,
    )
    if count != 1:
        raise ValueError("Expected exactly one top-level version field in family_hub/config.yaml")
    return updated


def build_changelog(releases: list[dict[str, Any]], limit_version: str) -> str | None:
    limit = parse_stable_version(f"v{limit_version}")
    if limit is None:
        raise ValueError(f"Invalid changelog version limit: {limit_version!r}")
    entries: dict[tuple[int, int, int], str] = {}
    for release in releases:
        if not isinstance(release, dict) or release.get("draft") or release.get("prerelease"):
            continue
        tag = release.get("tag_name")
        version = parse_stable_version(tag) if isinstance(tag, str) else None
        if version is None or version > limit:
            continue
        body = (release.get("body") or "").replace("\r\n", "\n").strip()
        body = re.sub(r"(?m)^(#{1,5}) ", r"#\1 ", body)
        entries[version] = body or "No release notes."
    if not entries:
        return None
    entries.setdefault((0, 1, 0), "First public release.")
    lines = ["# Changelog"]
    for version in sorted(entries, reverse=True):
        lines.extend(["", f"## {'.'.join(map(str, version))}", "", entries[version]])
    return "\n".join(lines) + "\n"


def fetch_pages(endpoint: str, token: str) -> list[dict[str, Any]]:
    url: str | None = f"{API}/{endpoint}?per_page=100"
    results: list[dict[str, Any]] = []
    while url:
        request = urllib.request.Request(
            url,
            headers={
                "Accept": "application/vnd.github+json",
                "Authorization": f"Bearer {token}",
                "User-Agent": "family-hub-addon-release-sync",
                "X-GitHub-Api-Version": "2022-11-28",
            },
        )
        with urllib.request.urlopen(request, timeout=30) as response:
            payload = json.load(response)
            if not isinstance(payload, list):
                raise ValueError(f"Unexpected GitHub API response for {endpoint}")
            results.extend(payload)
            link = response.headers.get("Link", "")
        match = re.search(r'<([^>]+)>; rel="next"', link)
        url = match.group(1) if match else None
    return results


def main() -> None:
    token = os.environ.get("GITHUB_TOKEN")
    if not token:
        raise SystemExit("GITHUB_TOKEN is required")
    config_path = ROOT / "family_hub/config.yaml"
    changelog_path = ROOT / "family_hub/CHANGELOG.md"
    config = config_path.read_text(encoding="utf-8")
    match = re.search(r"(?m)^version:\s*[\"']?([0-9]+\.[0-9]+\.[0-9]+)", config)
    if not match:
        raise SystemExit("Could not find add-on version in family_hub/config.yaml")
    current = match.group(1)
    latest = latest_stable_version(fetch_pages("tags", token), current)
    updated_config = update_config_version(config, latest)
    if updated_config != config:
        config_path.write_text(updated_config, encoding="utf-8")
        print(f"Updated add-on version: {current} -> {latest}")
    else:
        print(f"Add-on is already at {current}; no newer stable tag found")

    changelog = build_changelog(fetch_pages("releases", token), latest)
    if changelog is not None:
        existing = changelog_path.read_text(encoding="utf-8") if changelog_path.exists() else None
        if existing != changelog:
            changelog_path.write_text(changelog, encoding="utf-8")
            print("Updated add-on changelog")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, urllib.error.URLError) as exc:
        print(f"Release sync failed: {exc}", file=sys.stderr)
        raise SystemExit(1)
