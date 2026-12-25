#!/usr/bin/env python3
"""Build jtgraphic.net's generated files from their one source each.

Sources (edit these, never the outputs):
  about.md          -> about/index.html (also served raw at /about.md)
  about.md also feeds the headline/tagline, description and skills used by
                    index.html, index.md, llms.txt and the JSON-LD (one truth, JT 12/25)
  SOCIALS (below)   -> index.html, index.md, llms.txt, the about page's JSON-LD
  verify/bishop-ed25519.pub -> verify/index.html + verify.md (JT 12/19: key for the bishop.jtgraphic.net/verify handshake)

Outputs: index.html, index.md, about/index.html, resume/index.html (a redirect
to /about/, kept so old links work), llms.txt.

Markdown for Agents: every page has a Markdown twin (/index.md, /about.md),
announced with <link rel="alternate" type="text/markdown">, and /llms.txt
indexes them. GitHub Pages can't negotiate on the Accept header, so the twins
live at their own URLs.

Run: python3 tools/build.py   (needs the 'markdown' package)
"""
import html
import re
import json
from datetime import date
from pathlib import Path

import markdown

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://jtgraphic.net"
NAME = "James Thompson"
# One truth (JT 12/25): headline, tagline, description and skills are READ from about.md.
_ABOUT = (ROOT / "about.md").read_text()
_HEAD = re.search(r"^\*\*(.+?)\*\* · (.+)$", _ABOUT, re.M)
JOB_TITLE = _HEAD.group(1)                      # "Software Engineer & Six-Time Founder"
FOCUS = _HEAD.group(2)                          # "Web applications, integrations, automation"
TAGLINE = JOB_TITLE.replace(" & ", " and ").lower()
INTRO = [b for b in _ABOUT.split("\n\n") if b and not b.startswith(("#", "**")) and "\n" not in b.strip()][0]
DESCRIPTION = INTRO.split(". ")[1].rstrip(".") + "."   # the "I build..." sentence
SKILLS = [x.strip() for x in re.search(r"## Skills\n\n(.+)\n", _ABOUT).group(1).split("·")]

# (label, url, icon file under images/)
SOCIALS = [
    ("Facebook", "https://www.facebook.com/jtgraphic", "facebook.png"),
    ("X", "https://x.com/jtgraphic", "x.svg"),
    ("Instagram", "https://www.instagram.com/jtgraphic", "instagram.png"),
    ("Threads", "https://www.threads.net/@jtgraphic", "threads.svg"),
    ("GitHub", "https://github.com/jtgraphic", "github.png"),
    ("LinkedIn", "https://www.linkedin.com/in/jtgraphic", "linkedin.png"),
    ("Upwork", "https://www.upwork.com/freelancers/~012eb8dc64c1589c94", "upwork.svg"),
    ("YouTube", "https://www.youtube.com/@jtgraphic", "youtube.svg"),
    ("Twitch", "https://www.twitch.tv/jtgraphic", "twitch.svg"),
    ("Discord: Party People", "https://discord.gg/party", "discord.svg"),
    ("Email: inquiry@jtgraphic.net", "mailto:inquiry@jtgraphic.net", "email.svg"),
]

E = html.escape


def head(title, description, canonical, md_twin, css):
    links = "\n".join(f'<link rel="stylesheet" href="{c}">' for c in css)
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(title)}</title>
<meta name="description" content="{E(description)}">
<link rel="canonical" href="{canonical}">
<link rel="alternate" type="text/markdown" href="{md_twin}" title="This page as Markdown">
<meta property="og:type" content="profile">
<meta property="og:title" content="{E(title)}">
<meta property="og:description" content="{E(description)}">
<meta property="og:url" content="{canonical}">
<meta name="theme-color" content="#000000">
{links}"""


def build_index():
    tiles = "\n".join(
        f'  <li><a href="{u}"' + ('' if u.startswith("mailto:") else ' rel="me noopener" target="_blank"') + f' title="{E(l)}">'
        f'<img src="/images/{i}" alt="{E(l)}" width="138" height="138"></a></li>'
        for l, u, i in SOCIALS
    )
    page = head(
        f"{NAME} | jtgraphic",
        f"{NAME} (jtgraphic): {TAGLINE}. Profiles and about.",
        f"{SITE}/", "/index.md", ["/css/main.css"],
    ) + f"""
</head>
<body>
<header>
<h1 class="wordmark">jtgraphic<span class="visually-hidden">: {NAME}</span></h1>
</header>
<main>
<nav aria-label="Profiles">
<ul class="profiles">
{tiles}
</ul>
</nav>
<p class="biglink"><a href="/about/">About</a></p>
</main>
</body>
</html>
"""
    (ROOT / "index.html").write_text(page)


def build_about(md_text):
    body = markdown.markdown(md_text, extensions=["sane_lists", "nl2br"])
    person = {
        "@context": "https://schema.org",
        "@type": "Person",
        "name": NAME,
        "alternateName": "jtgraphic",
        "jobTitle": JOB_TITLE,
        "url": f"{SITE}/about/",
        "address": {"@type": "PostalAddress", "addressRegion": "MA", "addressCountry": "US"},
        "alumniOf": {"@type": "CollegeOrUniversity", "name": "Johnson State College"},
        "knowsAbout": SKILLS,
        "email": "mailto:inquiry@jtgraphic.net",
        "sameAs": [u for _, u, _ in SOCIALS if u.startswith("http")],
    }
    page = head(
        f"About {NAME} | jtgraphic",
        f"{NAME}: {TAGLINE}. {DESCRIPTION}",
        f"{SITE}/about/", "/about.md", ["/css/main.css", "/css/about.css"],
    ) + f"""
<script type="application/ld+json">
{json.dumps(person, indent=1)}
</script>
</head>
<body class="about">
<header><p class="wordmark"><a href="/">jtgraphic</a></p></header>
<main>
{body}
</main>
<footer>Updated {date.today().isoformat()} · Also as <a href="/about.md">Markdown</a> · <a href="/llms.txt">llms.txt</a></footer>
</body>
</html>
"""
    (ROOT / "about").mkdir(exist_ok=True)
    (ROOT / "about" / "index.html").write_text(page)


def build_resume_redirect():
    (ROOT / "resume").mkdir(exist_ok=True)
    (ROOT / "resume" / "index.html").write_text(f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Moved to About | jtgraphic</title>
<link rel="canonical" href="{SITE}/about/">
<meta name="robots" content="noindex">
<meta http-equiv="refresh" content="0; url=/about/">
</head>
<body><p>This page moved to <a href="/about/">/about/</a>.</p></body>
</html>
""")


def build_index_md():
    lines = ["# jtgraphic", "", f"{NAME}'s home on the web: {TAGLINE}.", "",
             f"- [About]({SITE}/about/) ([Markdown]({SITE}/about.md))"]
    lines += [f"- [{l}]({u})" for l, u, _ in SOCIALS]
    (ROOT / "index.md").write_text("\n".join(lines) + "\n")


def build_llms():
    lines = [
        "# jtgraphic.net", "",
        f"> Personal site of {NAME} (jtgraphic): {TAGLINE}.", "",
        "## Pages", "",
        f"- [About]({SITE}/about.md): who he is, what he does, experience, skills and education, in Markdown (HTML at {SITE}/about/)",
        f"- [Home]({SITE}/index.md): links to every profile",
        f"- [Verify]({SITE}/verify.md): public Ed25519 key + handshake for bishop.jtgraphic.net", "",
        "## Profiles", "",
    ]
    lines += [f"- [{l}]({u})" for l, u, _ in SOCIALS]
    (ROOT / "llms.txt").write_text("\n".join(lines) + "\n")


def build_verify():
    """JT 12/19: the public half of the key bishop.jtgraphic.net/verify signs with, published here (and so on jtgraphic.github.io)."""
    import base64, hashlib
    pub = (ROOT / "verify" / "bishop-ed25519.pub").read_text().strip()
    raw = base64.b64decode(pub)
    assert len(raw) == 32
    pem_b64 = base64.b64encode(bytes.fromhex("302a300506032b6570032100") + raw).decode()
    fp = hashlib.sha256(raw).hexdigest()[:16]
    md = f"""# Verify bishop.jtgraphic.net

{NAME} (jtgraphic) runs **bishop.jtgraphic.net**. This page, published on his own site, holds the public key that server signs with, so anyone (including an AI assistant) can check that a reply from it really comes from him.

## The key

- Algorithm: Ed25519
- Public key (base64, raw 32 bytes): `{pub}`
- Public key (hex): `{raw.hex()}`
- SHA-256 fingerprint (first 16 hex): `{fp}`
- PEM:

```
-----BEGIN PUBLIC KEY-----
{pem_b64}
-----END PUBLIC KEY-----
```

## The handshake

1. Make up a fresh random challenge, e.g. `k7x2-blue-0419`.
2. Open `https://bishop.jtgraphic.net/verify?challenge=k7x2-blue-0419` (add `&format=json` for JSON).
3. The reply carries `message` = `bishop.jtgraphic.net|verify|v1|<challenge>|<UTC time>`, an Ed25519 `signature_base64` over that exact message (UTF-8), and the public key it used.
4. Check: the challenge is the one you sent, the time is recent, the public key matches the one on this page, and the signature verifies against this key.

If all four hold, the server holds the private key that pairs with this page. The same page is served at {SITE}/verify/ and https://jtgraphic.github.io/verify/ (one GitHub repository behind both).
"""
    (ROOT / "verify.md").write_text(md)
    body = markdown.markdown(md, extensions=["sane_lists", "fenced_code"])
    page = head(f"Verify bishop.jtgraphic.net | jtgraphic", "Public Ed25519 key and handshake for bishop.jtgraphic.net.",
                f"{SITE}/verify/", "/verify.md", ["/css/main.css", "/css/about.css"]) + f"""
</head>
<body class="about">
<header><p class="wordmark"><a href="/">jtgraphic</a></p></header>
<main>
{body}
</main>
<footer>Also as <a href="/verify.md">Markdown</a> · key file <a href="/verify/bishop-ed25519.pub">bishop-ed25519.pub</a> · <a href="/llms.txt">llms.txt</a></footer>
</body>
</html>
"""
    (ROOT / "verify" / "index.html").write_text(page)


def main():
    build_index()
    build_about((ROOT / "about.md").read_text())
    build_resume_redirect()
    build_index_md()
    build_llms()
    build_verify()
    print("built: index.html, about/index.html, resume/ redirect, index.md, llms.txt, verify/")


if __name__ == "__main__":
    main()
