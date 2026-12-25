#!/usr/bin/env python3
"""Compile src/*.md into plain HTML pages in the repo root, and refresh the
blog-roll list in index.html. Standard library only: python3 build.py

Source format:
    ## Title

    2026.12.21 Monday, SF Bay Area
    Tags: for-agents, biography
    Track: Song by Artist
    Note: Shown under the date; may contain [links](page.html)
    Unlisted: yes (builds the page but leaves it off the home page)

    Paragraphs separated by blank lines.

    - A paragraph whose lines all start with "- "
    - becomes a bulleted list.
      - Lines indented by two spaces are nested under the one above.

Posts tagged "disputation" are styled with disputation.css; others stay plain.
In a disputation, [term]{explanation} gives the term a tooltip,
and {{(a reply that dismisses a claim)}} is set in gray.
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


def bullets(lines):
    items = []  # each is [text, nested texts]
    for line in lines:
        text = inline(line.strip()[2:])
        if line.startswith("  ") and items:
            items[-1][1].append(text)
        else:
            items.append([text, []])
    out = ["<ul>"]
    for text, nested in items:
        if nested:
            out += [f"\t<li>{text}", "\t<ul>"]
            out += [f"\t\t<li>{t}</li>" for t in nested]
            out += ["\t</ul>", "\t</li>"]
        else:
            out.append(f"\t<li>{text}</li>")
    return "\n".join(out + ["</ul>"])


def read_meta(lines):
    meta = {"date": "", "tags": "", "track": "", "note": "", "unlisted": ""}
    for line in lines:
        key, colon, value = line.partition(":")
        if colon and key.lower() in meta:
            meta[key.lower()] = value.strip()
        elif not meta["date"]:
            meta["date"] = line.strip()
    return meta


def parse(path):
    head, _, rest = path.read_text(encoding="utf-8").strip().partition("\n\n")
    lines = head.splitlines()
    title = lines[0].lstrip("#").strip()
    meta = read_meta(lines[1:])
    # The header's metadata may follow the title directly or after a blank line.
    if not meta["date"] and rest:
        block, _, rest = rest.partition("\n\n")
        meta = read_meta(block.splitlines())
    paragraphs = [p for p in rest.strip().split("\n\n") if p.strip()]
    return title, meta, paragraphs


def render(title, meta, paragraphs):
    date, tags, track = meta["date"], meta["tags"], meta["track"]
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
    if meta["note"]:
        out.append(f'<div class="note">{inline(meta["note"])}</div>')
    if track:
        out.append(f'<p>Track: {inline(track)}</p>\n')
    for p in paragraphs:
        lines = p.strip().split("\n")
        if all(line.startswith(("- ", "  - ")) for line in lines):
            out.append(bullets(lines) + "\n")
            continue
        p = " ".join(p.split("\n"))
        # The question that opens a disputation is centered by disputation.css.
        cls = ' class="question"' if p.startswith("**Disputation:**") else ""
        out.append(f'<p{cls}>{inline(p)}</p>\n')
    out += ['</article>', '</body>', '</html>', '']
    return "\n".join(out)


def main():
    posts = []
    for md in sorted(SRC.glob("*.md"), reverse=True):
        title, meta, paragraphs = parse(md)
        (ROOT / f"{md.stem}.html").write_text(
            render(title, meta, paragraphs), encoding="utf-8")
        if not meta["unlisted"]:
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
