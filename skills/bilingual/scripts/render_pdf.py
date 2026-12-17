#!/usr/bin/env python3
"""Explicit sentence-by-sentence override; use render_edition.py for the default layouts."""
import json
import re
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.parse import urlsplit

import fitz
from fontTools import subset
from fontTools.ttLib import TTFont


def render(data, output):
    pairs = data['pairs']
    if not pairs or pairs[0].get('kind') != 'title':
        raise ValueError('The first pair must be the title.')
    source, meta = data.get('source', ''), data.get('meta', '')
    units = []
    for p in pairs:
        kind, zh, en = p.get('kind', 'body'), p['zh'], p.get('en', '')
        if kind not in ('title', 'heading', 'body', 'label') or not zh.strip() or (not en.strip() and kind != 'label'):
            raise ValueError(f'Invalid pair {len(units) + 1}.')
        units.append((kind, zh, en))
    header = '中英逐句对照'; source_text = '原文 / Source' if urlsplit(source).scheme in ('http', 'https') else source
    corpus = ''.join(z + e for _, z, e in units) + header + source_text + meta + '0123456789 /'
    font = TTFont('/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc', fontNumber=0)
    sub = subset.Subsetter(); sub.populate(text=corpus); sub.subset(font)
    with TemporaryDirectory() as temp:
        path = Path(temp) / 'bilingual.ttf'; font.save(path); buf = path.read_bytes()
    f = fitz.Font(fontbuffer=buf)
    missing = sorted(c for c in set(corpus) if not c.isspace() and not f.has_glyph(ord(c)))
    if missing:
        raise ValueError(f'Font lacks these characters: {missing!r}')

    left, right, width, height = 53, 542.28, 595.28, 841.89
    limit = right - left
    ink, muted, rule = (.09, .11, .14), (.25, .30, .36), (.77, .80, .83)
    sizes = {'title': (21, 15), 'heading': (16, 12), 'label': (15, 12), 'body': (11.5, 10.5)}

    def length(s, size):
        return f.text_length(s, fontsize=size)

    def wrap(s, size, chinese=False):
        for line in s.expandtabs(4).splitlines():
            text = ''
            for token in re.findall(r'[A-Za-z0-9]+|.', line) if chinese else re.findall(r'\s+|\S+\s*', line):
                tokens = token if length(token.rstrip(), size) > limit else [token]
                for part in tokens:
                    cap = limit - 13 if chinese and part not in '，。；：、？！）》」”％' else limit
                    if text and length((text + part).rstrip(), size) > cap:
                        yield text.rstrip(); text = ''
                        if part.isspace():
                            continue
                    text += part
            yield text.rstrip()

    with fitz.open() as doc:
        toc, expected = [], []

        def put(page, txt, y, size, color):
            if txt:
                if length(txt, size) > limit + .1:
                    raise ValueError('Text exceeds line width.')
                page.insert_text((left, y), txt, fontname='Bilingual', fontsize=size, color=color)
                expected[page.number].append(txt)

        def new_page():
            page = doc.new_page(width=width, height=height)
            page.insert_font(fontname='Bilingual', fontbuffer=buf); expected.append([])
            put(page, header, 33, 9, muted); page.draw_line((left, 43), (right, 43), color=rule, width=.55)
            return page, 67

        page, y = new_page()
        for i, (kind, zh, en) in enumerate(units):
            zs, es = sizes[kind]
            zl, el = list(wrap(zh, zs, True)), list(wrap(en, es))
            needed = len(zl) * (zs + 4) + len(el) * (es + 3.5) + 8
            if kind == 'title':
                meta_lines = list(wrap(meta, 9.5, True)) + list(wrap(source_text, 9.5))
                needed += 15 * len(meta_lines) + 5
            if needed > 708:
                raise ValueError(f'Pair {i + 1} is too tall; split it at a logical boundary.')
            if y + needed + (44 if kind in ('heading', 'label') and i + 1 < len(units) else 0) > 783:
                page, y = new_page()
            if kind in ('heading', 'label'):
                toc.append([1, zh, len(doc)])
            for lines, size, leading, color in ((zl, zs, 4, ink), (el, es, 3.5, muted)):
                for line in lines:
                    put(page, line, y, size, color); y += size + leading
            if kind == 'title':
                for line in meta_lines:
                    put(page, line, y, 9.5, muted)
                    if line == '原文 / Source':
                        page.insert_link({'kind': fitz.LINK_URI, 'uri': source, 'from': fitz.Rect(left, y-11, left+length(line, 9.5), y+3)})
                    y += 15
                y += 5
            y += 8
        for page in doc:
            page.draw_line((left, 795), (right, 795), color=rule, width=.55)
            put(page, f'{page.number + 1} / {len(doc)}', 812, 9, muted)
        if toc:
            doc.set_toc(toc)
        doc.set_metadata({'title': pairs[0]['zh'] + ' / ' + pairs[0]['en'], 'subject': source})
        pdf = doc.tobytes(garbage=4, deflate=True)
    with fitz.open(stream=pdf, filetype='pdf') as check:
        norm = lambda s: re.sub(r'\s', '', s)
        for page, lines in zip(check, expected):
            if norm(page.get_text()) != norm(''.join(lines)):
                raise ValueError(f'Text readback mismatch on page {page.number + 1}.')
    with output.open('xb') as file:
        file.write(pdf)
    return len(expected)


if __name__ == '__main__':
    if len(sys.argv) != 3:
        sys.exit('usage: render_pdf.py pairs.json output.pdf')
    print(f'{render(json.loads(Path(sys.argv[1]).read_text(encoding="utf-8")), Path(sys.argv[2]))} pages')
