#!/usr/bin/env python3
"""Build the Cosmic Tilt support, privacy and credits pages.

    python3 cosmic-tilt/build.py ../CosmicTilt/CREDITS.md

support.md and privacy.md, beside this script, are the sources of
cosmic-tilt/index.html and cosmic-tilt/privacy/index.html. The credits page
is built from the app's own CREDITS.md, so the two never disagree. Re-run
after changing any of them; never edit the HTML by hand.

Handles the Markdown these files use: headings, paragraphs, bulleted lists
with wrapped lines, pipe tables, fenced code, links, bold, italics and code.
"""
import html
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def inline(text):
    text = html.escape(text, quote=False)
    text = re.sub(r'`([^`]+)`', r'<code>\1</code>', text)
    text = re.sub(r'\[([^\]]+)\]\(([^)\s]+)\)', r'<a href="\2">\1</a>', text)
    text = re.sub(r'\*\*([^*]+)\*\*', r'<strong>\1</strong>', text)
    text = re.sub(r'(?<![*\w])\*([^*\n]+)\*(?![*\w])', r'<em>\1</em>', text)
    # Bare URLs, outside tags and existing links.
    text = re.sub(r'(?<![">=])(https?://[^\s<),;]+[^\s<),;.])', r'<a href="\1">\1</a>', text)
    return text


def convert(markdown):
    lines = markdown.splitlines()
    out, i = [], 0
    while i < len(lines):
        line = lines[i]
        if not line.strip():
            i += 1
        elif line.startswith('```'):
            i += 1
            block = []
            while i < len(lines) and not lines[i].startswith('```'):
                block.append(lines[i]); i += 1
            i += 1
            out.append('<pre>' + html.escape('\n'.join(block)) + '</pre>')
        elif m := re.match(r'(#{1,4}) (.*)', line):
            level = len(m.group(1))
            if level > 1:  # the page supplies its own title
                out.append(f'<h{level}>{inline(m.group(2))}</h{level}>')
            i += 1
        elif line.startswith('|'):
            rows = []
            while i < len(lines) and lines[i].startswith('|'):
                rows.append([c.strip() for c in lines[i].strip('|').split('|')]); i += 1
            head, body = rows[0], [r for r in rows[2:]]
            out.append('<div class="table"><table><thead><tr>' + ''.join(f'<th>{inline(c)}</th>' for c in head)
                       + '</tr></thead><tbody>' + ''.join(
                           '<tr>' + ''.join(f'<td>{inline(c)}</td>' for c in r) + '</tr>' for r in body)
                       + '</tbody></table></div>')
        elif re.match(r'- ', line):
            items = []
            while i < len(lines) and (lines[i].startswith('- ') or (lines[i].startswith('  ') and items)):
                if lines[i].startswith('- '):
                    items.append(lines[i][2:].strip())
                else:
                    items[-1] += ' ' + lines[i].strip()
                i += 1
            out.append('<ul>' + ''.join(f'<li>{inline(t)}</li>' for t in items) + '</ul>')
        else:
            para = []
            while i < len(lines) and lines[i].strip() and not re.match(r'(#{1,4} |- |\||```)', lines[i]):
                para.append(lines[i].strip()); i += 1
            out.append(f'<p>{inline(" ".join(para))}</p>')
    return '\n'.join(out)


PAGES = [
    # (source, target, title, heading)
    ('support.md', 'index.html', 'Cosmic Tilt — Support', 'Cosmic Tilt'),
    ('privacy.md', 'privacy/index.html', 'Cosmic Tilt — Privacy policy', 'Privacy policy'),
    (None, 'credits/index.html', 'Cosmic Tilt — Data and image credits', 'Data and image credits'),
]

if __name__ == '__main__':
    credits = Path(sys.argv[1])
    template = (HERE / 'page.html').read_text()
    for source, target, title, heading in PAGES:
        text = (HERE / source).read_text() if source else credits.read_text()
        url = '/cosmic-tilt/' + target.removesuffix('index.html')
        page = (template.replace('{{title}}', title).replace('{{heading}}', heading)
                .replace('{{body}}', convert(text))
                .replace(f'<a href="{url}">', f'<a href="{url}" aria-current="page">'))
        path = HERE / target
        path.parent.mkdir(exist_ok=True)
        path.write_text(page)
        print(f'Wrote {path.relative_to(HERE.parent)}')
