#!/usr/bin/env python3
"""Compile src/*.md into plain HTML pages in the repo root, and refresh the
blog-roll list in index.html. Standard library only: python3 build.py

Source format:
    ## Title

    2026.12.21 Monday, SF Bay Area
    Tags: for-agents, biography
    Track: Song by Artist

    Paragraphs separated by blank lines.

Posts tagged "disputation" are styled with disputation.css; others stay plain.
In a disputation, [term]{explanation} gives the term a tooltip,
and {{(a reply that dismisses a claim)}} is set in dark red.
"""
import html
import re
from pathlib import Path

ROOT = Path(__file__).parent
SRC = ROOT / "src"


def inline(text):
    text = html.escape(text, quote=False)
    text = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", r'<a href="\2">\1</a>', text)
    text = re.sub(r"\[([^\]]+)\]\{([^}]+)\}",
                  r'<span class="tip" tabindex="0">\1<span>\2</span></span>', text)
    text = re.sub(r"\{\{(.+?)\}\}", r'<span class="reply">\1</span>', text)
    text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"\*(.+?)\*", r"<em>\1</em>", text)
    return text


def parse(path):
    head, _, rest = path.read_text(encoding="utf-8").strip().partition("\n\n")
    lines = head.splitlines()
    title = lines[0].lstrip("#").strip()
    date, tags, track = "", "", ""
    for line in lines[1:]:
        if line.startswith("Tags:"):
            tags = line[5:].strip()
        elif line.startswith("Track:"):
            track = line[6:].strip()
        elif not date:
            date = line.strip()
    # The header's metadata may follow the title directly or after a blank line.
    if not date and rest:
        meta, _, rest = rest.partition("\n\n")
        for line in meta.splitlines():
            if line.startswith("Tags:"):
                tags = line[5:].strip()
            elif line.startswith("Track:"):
                track = line[6:].strip()
            elif not date:
                date = line.strip()
    paragraphs = [" ".join(p.split("\n")) for p in rest.strip().split("\n\n") if p.strip()]
    return title, date, tags, track, paragraphs


def render(title, date, tags, track, paragraphs):
    out = ['<!DOCTYPE html>', '<html lang="en">', '<head>', '\t<meta charset="utf-8">',
           f'\t<title>{html.escape(title)}</title>']
    if tags:
        out.append(f'\t<meta name="keywords" content="{html.escape(tags)}">')
    if "disputation" in [t.strip() for t in tags.split(",")]:
        out += ['\t<meta name="viewport" content="width=device-width, initial-scale=1">',
                '\t<link rel="stylesheet" href="disputation.css">']
    out += ['</head>', '', '<body>', '<article>', f'<h1>{html.escape(title)}</h1>']
    if date:
        out.append(f'<h3>{html.escape(date)}</h3>')
    if track:
        out.append(f'<p>Track: {inline(track)}</p>\n')
    out += [f'<p>{inline(p)}</p>\n' for p in paragraphs]
    out += ['</article>', '</body>', '</html>', '']
    return "\n".join(out)


def main():
    posts = []
    for md in sorted(SRC.glob("*.md"), reverse=True):
        title, date, tags, track, paragraphs = parse(md)
        (ROOT / f"{md.stem}.html").write_text(
            render(title, date, tags, track, paragraphs), encoding="utf-8")
        posts.append((md.stem, title))
        print(f"built {md.stem}.html")

    index = ROOT / "index.html"
    items = "\n".join(
        f'\t<li><a href="{stem}.html">{html.escape(t)}</a></li>' for stem, t in posts)
    text = index.read_text(encoding="utf-8")
    new, n = re.subn(r'(<ul class="blog-roll">\n).*?(\n</ul>)',
                     lambda m: m.group(1) + items + m.group(2), text, flags=re.S)
    if n:
        index.write_text(new, encoding="utf-8")
        print("updated index.html")
    else:
        print('index.html has no <ul class="blog-roll"> to update')


if __name__ == "__main__":
    main()
