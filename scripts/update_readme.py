#!/usr/bin/env python3
"""Update the auto-managed Recently Active section in README.md from GitHub."""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import urllib.error
import urllib.request
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_README = ROOT / "README.md"

START_MARKER = "<!-- RECENT_ACTIVITY:START -->"
END_MARKER = "<!-- RECENT_ACTIVITY:END -->"

DEFAULT_USERNAME = "cleanunicorn"
EXTRA_REPOS = ("earheart-hq/earheart",)
EXCLUDED_REPOS = {
    "cleanunicorn/cleanunicorn",
    "cleanunicorn/cleanunicorn.github.io",
    "cleanunicorn/dotfiles",
    "cleanunicorn/local-config",
}

# Fallback descriptions used only when a repo's GitHub description is empty.
DESCRIPTION_FALLBACKS = {
    "cleanunicorn/bb-plugin-chief-of-staff": "bb plugin that moves GitHub issues through a custom agent workflow",
    "cleanunicorn/dispatch": "Orchestrate Claude Code agents from Slack in one Go binary",
    "cleanunicorn/quill": "CLI transcription for audio, YouTube, and podcasts with faster-whisper",
}


@dataclass(frozen=True)
class RepoItem:
    full_name: str
    name: str
    html_url: str
    description: str
    language: str
    stars: int
    pushed_at: str
    is_fork: bool = False
    is_archived: bool = False

    @property
    def pushed_date(self) -> str:
        return self.pushed_at[:10] if self.pushed_at else "—"


def _github_get_json(url: str, token: str | None = None) -> object:
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "cleanunicorn-profile-updater",
        "X-GitHub-Api-Version": "2022-11-28",
    }
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def _parse_repo(raw: dict) -> RepoItem:
    full_name = str(raw["full_name"])
    raw_desc = (raw.get("description") or "").strip()
    description = raw_desc or DESCRIPTION_FALLBACKS.get(full_name, "")
    return RepoItem(
        full_name=full_name,
        name=str(raw["name"]),
        html_url=str(raw["html_url"]),
        description=description,
        language=(raw.get("language") or "—").strip() or "—",
        stars=int(raw.get("stargazers_count") or 0),
        pushed_at=str(raw.get("pushed_at") or ""),
        is_fork=bool(raw.get("fork", False)),
        is_archived=bool(raw.get("archived", False)),
    )


def fetch_repos(
    username: str = DEFAULT_USERNAME,
    extra_repos: Iterable[str] = EXTRA_REPOS,
    token: str | None = None,
) -> list[RepoItem]:
    url = (
        f"https://api.github.com/users/{username}/repos"
        "?sort=pushed&direction=desc&per_page=30&type=owner"
    )
    raw_list = _github_get_json(url, token=token)
    if not isinstance(raw_list, list):
        raise RuntimeError(f"Unexpected GitHub API payload for {username}")

    by_full_name: dict[str, RepoItem] = {}
    for raw in raw_list:
        item = _parse_repo(raw)
        by_full_name[item.full_name.lower()] = item

    for slug in extra_repos:
        if slug.lower() in by_full_name:
            continue
        try:
            raw = _github_get_json(f"https://api.github.com/repos/{slug}", token=token)
            if isinstance(raw, dict) and "full_name" in raw:
                item = _parse_repo(raw)
                by_full_name[item.full_name.lower()] = item
        except urllib.error.URLError:
            continue

    return list(by_full_name.values())


def select_recent_repos(
    repos: Iterable[RepoItem],
    limit: int = 6,
    excluded: set[str] | None = None,
) -> list[RepoItem]:
    excluded_lower = {r.lower() for r in (excluded if excluded is not None else EXCLUDED_REPOS)}
    eligible = [
        r
        for r in repos
        if not r.is_fork
        and not r.is_archived
        and r.full_name.lower() not in excluded_lower
        and (r.description or r.stars > 0)
    ]
    eligible.sort(key=lambda r: (r.pushed_at, r.stars, r.full_name), reverse=True)
    return eligible[:limit]


def _escape_cell(text: str) -> str:
    return text.replace("|", "\\|").replace("\n", " ").strip()


def _truncate(text: str, max_len: int = 92) -> str:
    cleaned = " ".join(text.split())
    if len(cleaned) <= max_len:
        return cleaned
    cut = cleaned[: max_len - 1]
    if " " in cut:
        cut = cut.rsplit(" ", 1)[0]
    return cut.rstrip(" ,.;:-—") + "…"


def render_recent_table(repos: list[RepoItem], owner: str = DEFAULT_USERNAME) -> str:
    if not repos:
        return "_No recent public activity found._"

    lines = [
        "| Repository | Focus | Stack | Updated |",
        "| :--- | :--- | :--- | :--- |",
    ]
    for repo in repos:
        display_name = (
            repo.name
            if repo.full_name.lower().startswith(f"{owner.lower()}/")
            else repo.full_name
        )
        star_suffix = f" `★ {repo.stars}`" if repo.stars > 0 else ""
        repo_cell = f"[**{display_name}**]({repo.html_url}){star_suffix}"
        desc_cell = _escape_cell(_truncate(repo.description)) if repo.description else "—"
        lang_cell = f"`{_escape_cell(repo.language)}`" if repo.language != "—" else "—"
        lines.append(f"| {repo_cell} | {desc_cell} | {lang_cell} | `{repo.pushed_date}` |")

    return "\n".join(lines)


def replace_section(content: str, new_body: str) -> str:
    pattern = re.compile(
        rf"({re.escape(START_MARKER)}\n).*?(\n{re.escape(END_MARKER)})",
        re.DOTALL,
    )
    if not pattern.search(content):
        raise ValueError(f"Markers {START_MARKER} / {END_MARKER} not found in README")
    return pattern.sub(lambda m: f"{m.group(1)}{new_body}{m.group(2)}", content, count=1)


def update_readme(
    readme_path: Path = DEFAULT_README,
    username: str = DEFAULT_USERNAME,
    limit: int = 6,
    token: str | None = None,
    dry_run: bool = False,
) -> bool:
    repos = fetch_repos(username=username, token=token)
    selected = select_recent_repos(repos, limit=limit)
    table = render_recent_table(selected, owner=username)

    current = readme_path.read_text(encoding="utf-8")
    updated = replace_section(current, table)

    if updated == current:
        return False
    if not dry_run:
        readme_path.write_text(updated, encoding="utf-8")
    return True


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Update Recently Active repos in README.md")
    parser.add_argument("--readme", type=Path, default=DEFAULT_README)
    parser.add_argument("--username", default=DEFAULT_USERNAME)
    parser.add_argument("--limit", type=int, default=6)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)

    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    changed = update_readme(
        readme_path=args.readme,
        username=args.username,
        limit=args.limit,
        token=token,
        dry_run=args.dry_run,
    )
    state = "would update" if args.dry_run else "updated"
    print(f"README {state}" if changed else "README already up to date")
    return 0


if __name__ == "__main__":
    sys.exit(main())
