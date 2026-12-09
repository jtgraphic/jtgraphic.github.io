#!/usr/bin/env python3
"""Build jtgraphic.net's generated files from their one source each.

Sources (edit these, never the outputs):
  resume.md          -> resume/index.html  (the resume; also served raw at /resume.md)
  SOCIALS (below)    -> the icon row in index.html (between the BUILD markers),
                        index.md, llms.txt, and the resume's JSON-LD sameAs

Markdown twins (/resume.md, /index.md) and /llms.txt follow the
"Markdown for Agents" idea: an AI agent can read the same content as clean
Markdown, found via <link rel="alternate" type="text/markdown"> and llms.txt.
GitHub Pages can't negotiate on the Accept header, so the twins live at
their own URLs.

Run: python3 tools/build.py   (needs the 'markdown' package)
"""
import html
import json
import re
from datetime import date
from pathlib import Path

import markdown

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://jtgraphic.net"

# (label, url, icon file under images/)
SOCIALS = [
    ("Facebook", "https://www.facebook.com/jtgraphic", "facebook.png"),
    ("X (Twitter)", "https://x.com/jtgraphic", "twitter.png"),
    ("Instagram", "https://www.instagram.com/jtgraphic", "instagram.png"),
    ("Threads", "https://www.threads.net/@jtgraphic", "threads.svg"),
    ("GitHub", "https://github.com/jtgraphic", "github.png"),
    ("LinkedIn", "https://www.linkedin.com/in/jtgraphic", "linkedin.png"),
    ("Upwork", "https://www.upwork.com/freelancers/~012eb8dc64c1589c94", "upwork.svg"),
    ("YouTube", "https://www.youtube.com/@jtgraphic", "youtube.svg"),
    ("Twitch", "https://www.twitch.tv/jtgraphic", "twitch.svg"),
    ("Discord: Party People", "https://discord.gg/party", "discord.svg#social-discord"),
]


def resume_html(md_text: str) -> str:
    # nl2br: a line break inside a paragraph stays a line break.
    body = markdown.markdown(md_text, extensions=["sane_lists", "nl2br"])
    person = {
        "@context": "https://schema.org",
        "@type": "Person",
        "name": "James Thompson",
        "alternateName": "jtgraphic",
        "jobTitle": "AI Automation & Integration Engineer",
        "url": f"{SITE}/resume/",
        "address": {"@type": "PostalAddress", "addressRegion": "MA", "addressCountry": "US"},
        "alumniOf": {"@type": "CollegeOrUniversity", "name": "Johnson State College"},
        "knowsAbout": ["AI agents", "Claude", "Automation", "API integration",
                       "Google Apps Script", "Node.js", "PHP", "Python", "AWS"],
        "sameAs": [u for _, u, _ in SOCIALS],
    }
    built = date.today().isoformat()
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>James Thompson: Resume | jtgraphic</title>
<meta name="description" content="James Thompson: AI automation and integration engineer, six-time founder. Claude agents, Apps Script, APIs, Node.js, PHP, Python, AWS.">
<link rel="canonical" href="{SITE}/resume/">
<link rel="alternate" type="text/markdown" href="/resume.md" title="This resume as Markdown">
<link href="/css/main.css" rel="stylesheet" type="text/css">
<link href="/css/resume.css" rel="stylesheet" type="text/css">
<script type="application/ld+json">
{json.dumps(person, indent=1)}
</script>
</head>
<body class="resume">
<header class="top"><a href="/">jtgraphic</a></header>
<main>
{body}
</main>
<footer>Updated {built} · Also as <a href="/resume.md">Markdown</a> · <a href="/llms.txt">llms.txt</a></footer>
</body>
</html>
"""


def icon_row() -> str:
    out = []
    for label, url, icon in SOCIALS:
        out.append(
            f'<a class="site" href="{url}" target="_blank" rel="me noopener" title="{html.escape(label)}">'
            f'<img src="images/{icon}" alt="{html.escape(label)}" /></a>'
        )
    # No whitespace between tiles (inline-block gaps).
    return "      " + "<!--\n      -->".join(out)


def build_index():
    p = ROOT / "index.html"
    s = p.read_text()
    new = re.sub(
        r"(<!-- BUILD:socials -->).*?(<!-- /BUILD:socials -->)",
        lambda m: m.group(1) + "\n" + icon_row() + "\n      " + m.group(2),
        s, flags=re.S,
    )
    if new == s and "BUILD:socials" not in s:
        raise SystemExit("index.html has no BUILD:socials markers")
    p.write_text(new)


def build_index_md():
    lines = ["# jtgraphic", "", "James Thompson's home on the web.", "",
             f"- [Resume]({SITE}/resume/) ([Markdown]({SITE}/resume.md))"]
    lines += [f"- [{label}]({url})" for label, url, _ in SOCIALS]
    (ROOT / "index.md").write_text("\n".join(lines) + "\n")


def build_llms():
    lines = [
        "# jtgraphic.net",
        "",
        "> Personal site of James Thompson (jtgraphic): AI automation and integration engineer and six-time founder.",
        "",
        "## Pages",
        "",
        f"- [Resume]({SITE}/resume.md): experience, skills and education, in Markdown (HTML at {SITE}/resume/)",
        f"- [Home]({SITE}/index.md): links to every profile",
        "",
        "## Profiles",
        "",
    ]
    lines += [f"- [{label}]({url})" for label, url, _ in SOCIALS]
    (ROOT / "llms.txt").write_text("\n".join(lines) + "\n")


def main():
    md_text = (ROOT / "resume.md").read_text()
    (ROOT / "resume").mkdir(exist_ok=True)
    (ROOT / "resume" / "index.html").write_text(resume_html(md_text))
    build_index()
    build_index_md()
    build_llms()
    print("built: resume/index.html, index.html socials, index.md, llms.txt")


if __name__ == "__main__":
    main()
