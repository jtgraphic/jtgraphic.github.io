# jtgraphic.net

Static site on GitHub Pages (`.nojekyll`: files are served as-is).

## One source per fact
- `resume.md` is the resume. Edit it, then run `python3 tools/build.py` (needs `pip install markdown`).
- Social links live in `SOCIALS` in `tools/build.py`.
- The build writes `resume/index.html`, the icon row in `index.html` (between the BUILD markers), `index.md` and `llms.txt`. Don't edit those by hand.

## Markdown for agents
Every page has a Markdown twin (`/resume.md`, `/index.md`) linked with `<link rel="alternate" type="text/markdown">`, plus `/llms.txt` as the agent index. The resume also carries schema.org `Person` JSON-LD. GitHub Pages can't negotiate on `Accept: text/markdown`; that needs an edge (Cloudflare or CloudFront) in front.
