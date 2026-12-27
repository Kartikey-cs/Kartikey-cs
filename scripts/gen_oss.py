"""Refresh the open-source section of README.md (between the OSS markers).

Finds pull requests the user opened in repositories they don't own, keeps the
merged and still-open ones (closed-unmerged are skipped), groups them by
project and writes a short list. New contributions appear automatically on the
next daily run. Uses $GITHUB_TOKEN when set; works without it locally.
If the API can't be reached, the README is left untouched.

    python scripts/gen_oss.py
"""
from __future__ import annotations

import datetime as dt
import json
import os
import re
import sys
import urllib.parse
import urllib.request
from pathlib import Path

USER = "Kartikey-cs"
README = Path(__file__).resolve().parent.parent / "README.md"
START, END = "<!-- OSS:START -->", "<!-- OSS:END -->"


def api(path: str) -> dict:
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "profile-card-generator"}
    if os.environ.get("GITHUB_TOKEN"):
        headers["Authorization"] = f"Bearer {os.environ['GITHUB_TOKEN']}"
    req = urllib.request.Request("https://api.github.com" + path, headers=headers)
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def short_stars(n: int) -> str:
    return f"{n / 1000:.0f}k" if n >= 1000 else str(n)


def collect() -> dict[str, dict]:
    q = urllib.parse.quote(f"author:{USER} type:pr -user:{USER}")
    items = api(f"/search/issues?q={q}&per_page=100&sort=created&order=desc")["items"]
    projects: dict[str, dict] = {}
    for it in items:
        merged = it["pull_request"].get("merged_at")
        if it["state"] == "closed" and not merged:
            continue  # closed without merging: not a contribution
        repo = it["repository_url"].split("/repos/")[1]
        if repo not in projects:
            info = api(f"/repos/{repo}")
            projects[repo] = {"stars": info["stargazers_count"], "prs": []}
        projects[repo]["prs"].append({
            "number": it["number"], "title": it["title"].strip(), "url": it["html_url"],
            "status": f"merged {dt.date.fromisoformat(merged[:10]):%b %Y}" if merged else "open, in review",
        })
    return projects


def block(projects: dict[str, dict]) -> str:
    merged = sum(1 for p in projects.values() for pr in p["prs"] if pr["status"].startswith("merged"))
    lines = [START]
    if not projects:
        lines.append("_First contributions in progress._")
    else:
        where = f"across {len(projects)} projects " if len(projects) > 1 else ""
        lines.append(f"**{merged} merged pull request{'s' if merged != 1 else ''}** {where}so far:\n")
        for repo, p in sorted(projects.items(), key=lambda kv: -kv[1]["stars"]):
            lines.append(f"- **[{repo}](https://github.com/{repo})** ★{short_stars(p['stars'])}")
            for pr in p["prs"]:
                title = pr["title"].replace("[", "\\[").replace("]", "\\]")  # keep [tags] from breaking links
                lines.append(f"  - [#{pr['number']}]({pr['url']}) {title} · _{pr['status']}_")
    lines.append(END)
    return "\n".join(lines)


def main() -> None:
    try:
        projects = collect()
    except Exception as e:  # network hiccup, rate limit, API change…
        print(f"GitHub fetch failed ({e}); leaving README untouched.")
        sys.exit(0)
    text = README.read_text(encoding="utf-8")
    pattern = re.compile(re.escape(START) + r".*?" + re.escape(END), re.S)
    if not pattern.search(text):
        sys.exit("README is missing the OSS:START / OSS:END markers")
    README.write_text(pattern.sub(lambda _: block(projects), text), encoding="utf-8")
    print(f"open source: {sum(len(p['prs']) for p in projects.values())} PRs in {len(projects)} projects")


if __name__ == "__main__":
    main()
