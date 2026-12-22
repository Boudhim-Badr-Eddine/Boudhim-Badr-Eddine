"""Writes the project table in README.md from the owner's public repositories.

Runs in .github/workflows/projects.yml. A repository's own GitHub description and
topics are used; projects.txt adds the private ones.
"""
import html
import json
import os
import re
import time
import urllib.error
import urllib.request
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).parent.parent
README = ROOT / "README.md"


def listed():
    """projects.txt: name | what it does | languages."""
    entries = {}
    for line in (ROOT / "projects.txt").read_text().splitlines():
        if line.strip() and not line.lstrip().startswith("#"):
            name, about, languages = ([part.strip() for part in line.split("|")] + ["", ""])[:3]
            entries[name] = (about, [l.strip() for l in languages.split(",") if l.strip()])
    return entries


# Private code is never linked, only named and described. The workflow cannot see
# private repositories, so those come from the file. One that becomes public is
# picked up from GitHub and linked instead.
LISTED = listed()
LOGOS = {"TypeScript": "typescript", "JavaScript": "javascript", "Python": "python"}
MARKUP = {"CSS", "HTML", "SCSS", "Dockerfile", "Shell", "Makefile", "Mako", "Procfile"}


def api(path):
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "profile-readme"}
    if os.environ.get("GITHUB_TOKEN"):
        headers["Authorization"] = f"Bearer {os.environ['GITHUB_TOKEN']}"
    request = urllib.request.Request("https://api.github.com" + path, headers=headers)
    for attempt in range(5):
        try:
            return json.load(urllib.request.urlopen(request, timeout=30))
        except urllib.error.HTTPError as error:
            if error.code < 500 or attempt == 4:  # only the server's own hiccups are worth retrying
                raise
            time.sleep(5 * 2 ** attempt)


def repositories(owner):
    found, page = [], 1
    while True:
        batch = api(f"/users/{owner}/repos?type=owner&per_page=100&page={page}")
        found += batch
        if len(batch) < 100:
            break
        page += 1
    if not found:  # even the profile repo is missing, so the answer is wrong
        raise SystemExit("No repositories returned; leaving the table as it is.")
    keep = [r for r in found if not (r["private"] or r["fork"] or r["archived"]) and r["name"].lower() != owner.lower()]
    return sorted(keep, key=lambda r: r["pushed_at"], reverse=True)


def chip(language):
    if language in LOGOS:
        return f'<img src="design/logos/{LOGOS[language]}-grey.svg" width="18" height="18" alt="{language}" title="{language}">'
    return f"<code>{html.escape(language)}</code>"


def title_of(name):
    words = re.split(r"[-_]+", name.strip("-_"))
    return html.escape(" ".join("AI" if w.lower() == "ai" else w if w != w.lower() else w.capitalize() for w in words))


def private_row(name):
    languages = LISTED[name][1]
    return (f'<tr>\n<td><b>{title_of(name)}</b></td>\n<td>{html.escape(LISTED[name][0]) or "–"}</td>\n'
            f'<td>{" ".join(chip(l) for l in languages)}</td>\n<td align="center">–</td>\n<td align="right"><sub>Private code</sub></td>\n</tr>')


def row(repo, languages):
    name = repo["name"]
    title = title_of(name)
    about = html.escape(repo["description"] or LISTED.get(name, ("", []))[0])
    main = [l for l in sorted(languages, key=languages.get, reverse=True) if l not in MARKUP][:3]
    topics = [f"<code>{html.escape(t)}</code>" for t in repo.get("topics", [])[:4]]
    built = " ".join([chip(l) for l in main] + topics)
    live = f'<br><a href="{html.escape(repo["homepage"])}">Live site</a>' if (repo.get("homepage") or "").startswith("https://") else ""
    stars = f"★ {repo['stargazers_count']}" if repo["stargazers_count"] else "–"
    updated = f"{datetime.fromisoformat(repo['pushed_at'].replace('Z', '+00:00')):%b %Y}"
    return (f'<tr>\n<td><a href="{repo["html_url"]}"><b>{title}</b></a>{live}</td>\n<td>{about or "–"}</td>\n'
            f'<td>{built or "–"}</td>\n<td align="center">{stars}</td>\n<td align="right"><sub>{updated}</sub></td>\n</tr>')


def table(rows):
    head = ('<table width="100%">\n<thead>\n<tr><th align="left" width="22%">Project</th><th align="left" width="40%">What it does</th>'
            '<th align="left" width="18%">Built with</th><th width="9%">Stars</th><th align="right" width="11%">Updated</th></tr>\n</thead>\n<tbody>')
    return "\n".join([head, *rows, "</tbody>\n</table>"])


def write(rows):
    start, end = "<!-- projects:start -->", "<!-- projects:end -->"
    text = README.read_text()
    new = re.sub(f"{start}.*?{end}", lambda _: f"{start}\n{table(rows)}\n{end}", text, flags=re.S)
    README.write_text(new)


if __name__ == "__main__":
    owner = os.environ.get("GITHUB_REPOSITORY_OWNER", "Boudhim-Badr-Eddine")
    repos = repositories(owner)
    rows = [row(r, api(f"/repos/{r['full_name']}/languages")) for r in repos]
    public = {r["name"] for r in repos}
    rows += [private_row(name) for name in LISTED if name not in public]
    write(rows)
    print(f"{len(rows)} projects listed")
