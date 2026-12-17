#!/usr/bin/env python3
"""Render an ordered bilingual edition; route by reading structure, not source URL."""
import json
import math
import re
import sys
from io import BytesIO
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

import fitz
from fontTools import subset
from fontTools.ttLib import TTFont

A4 = 595.28, 841.89
LEFT, TOP, GUTTER, MIN_COLUMN = 48, 65, 22, 175
INK, EN, MUTED, RULE, BLUE = [tuple(bytes.fromhex(s)[i] / 255 for i in range(3)) for s in
                             ('171E2A', '333F51', '49596F', 'C9D3E0', '214FB5')]
TEXT = (12, 17), (11.5, 16)
HEADING = (17, 22), (13, 18)
SMALL = (10.5, 15), (10.5, 15)
FIXED = (9.5, 14)


def route(data):
    if 'entries' in data:
        if not data['entries'] or 'groups' in data or 'scale' in data:
            raise ValueError('Collection requires entries only.')
        return 'collection'
    groups = data['groups']
    if not groups:
        raise ValueError('Missing edition groups.')
    kinds = {g.get('kind', 'paragraph') for g in groups}
    if 'rank' in kinds or 'scale' in data:
        if kinds != {'rank'} or 'scale' not in data:
            raise ValueError('Comparison requires rank rows on one explicit common scale.')
        return 'comparison'
    if 'turn' in kinds:
        if kinds - {'turn', 'heading'}:
            raise ValueError('Transcript takes time-anchored turns and optional headings.')
        return 'transcript'
    if kinds - {'paragraph', 'heading', 'shared', 'table'}:
        raise ValueError(f'Unsupported groups: {kinds}')
    return 'technical' if kinds & {'shared', 'table'} else 'article'


def font(path, corpus, index=None):
    t = TTFont(path, **({'fontNumber': index} if index is not None else {}))
    sub = subset.Subsetter(); sub.populate(text=corpus); sub.subset(t)
    buf = BytesIO(); t.save(buf)
    return fitz.Font(fontbuffer=buf.getvalue())


def uri(value):
    try:
        u = urlsplit(value)
        return u.scheme in ('https', 'http') and bool(u.hostname) and not (u.username or u.password) and u.port != 0
    except ValueError:
        return False


def youtube_id(value):
    url = urlsplit(value)
    if url.hostname == 'youtu.be':
        return url.path.removeprefix('/')
    if url.hostname in ('youtube.com', 'www.youtube.com', 'm.youtube.com'):
        if url.path == '/watch':
            return parse_qs(url.query).get('v', [''])[0]
        if url.path.startswith(('/shorts/', '/live/')):
            return url.path.rsplit('/', 1)[-1]
    return ''


def normalize(text):
    return re.sub(r'\s', '', text)


def bilingual(item):
    pair = item['zh'], item['en']
    if not all(isinstance(t, str) and t.strip() for t in pair):
        raise ValueError('Each bilingual block must contain both languages.')
    return pair


class Edition:
    def __init__(self, data, page_size, asset_root):
        self.data, self.asset_root = data, asset_root
        self.w, self.h = page_size
        self.right, self.bottom = self.w - LEFT, self.h - 64
        self.span = self.right - LEFT
        self.doc = fitz.open()
        self.toc, self.expected, self.links = [], [], []
        self.short, self.running_transcript = '', False
        corpus = json.dumps(data, ensure_ascii=False) + (
            '双语阅读版 目录 Contents 原文 Source 中文 English 页 排名 评分 续 时间 近似 '
            '比较总览 Comparison 明细 Details — · ~ 来源位置 0 1 2 3 4 5 6 7 8 9 . / : -')
        self.fonts = {
            'ZH': font('/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc', corpus, 0),
            'EN': font('/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf', corpus),
            # PDF base monospace is enough for ASCII code; preserve non-ASCII with ZH.
            'CODE': fitz.Font('cour'),
        }

    def measure(self, text, size, face):
        return self.fonts[face].text_length(text, fontsize=size)

    def lines(self, text, cap, style, face='ZH', color=INK):
        size, lead = style
        out = []
        for logical in text.expandtabs(4).split('\n'):
            tag = face if all(c.isspace() or self.fonts[face].has_glyph(ord(c)) for c in logical) else 'ZH'
            # Allow CJK line breaks without breaking Latin words unless one exceeds the line.
            tokens = re.findall(r'[^\s\u3000-\u9fff\uff00-\uffef—]+—?|.', logical) if face != 'CODE' else re.findall(r'\S+|.', logical)
            line = ''
            for token in tokens:
                parts = token if self.measure(token, size, tag) > cap else [token]
                for part in parts:
                    if line and self.measure(line + part, size, tag) > cap:
                        carry = ''
                        if face == 'ZH' and len(line.rstrip()) > 1:
                            last = line.rstrip()[-1]
                            if last in '（《【「“' or (part in '，。；：、？！）》】」”％' and ord(last) >= 0x3000):
                                line = line.rstrip(); line, carry = line[:-1], last
                        out.append((line.rstrip(), size, lead, tag, color)); line = carry
                        if part.isspace() and face != 'CODE':
                            continue
                    line += part
            out.append((line.rstrip(), size, lead, tag, color))
        return out

    @staticmethod
    def height(lines):
        return sum(line[2] for line in lines)

    def put(self, line, x, y):
        text, size, _, face, color = line
        if not text.strip():
            return
        if not all(c.isspace() or self.fonts[face].has_glyph(ord(c)) for c in text):
            raise ValueError(f'Missing PDF font glyph: {text!r}')
        if x < LEFT - .05 or x + self.measure(text, size, face) > self.right + .05:
            raise ValueError(f'Text exceeds PDF grid: {text!r}')
        pos = (x, y + size)
        self.page.insert_text(pos, text, fontname='cour' if face == 'CODE' else face, fontsize=size, color=color)
        self.expected[self.page.number].append(text)

    def print_lines(self, lines, x, y):
        for line in lines:
            self.put(line, x, y); y += line[2]
        return y

    def rule(self, y):
        self.page.draw_line((LEFT, y), (self.right, y), color=RULE, width=.55)

    def new_page(self):
        self.page = self.doc.new_page(width=self.w, height=self.h)
        self.expected.append([])
        for face in ('ZH', 'EN'):
            self.page.insert_font(fontname=face, fontbuffer=self.fonts[face].buffer)
        self.put(('双语阅读版', 9, 12, 'ZH', BLUE), LEFT, 24)
        if self.short:
            size = self.measure(self.short, 9, 'ZH')
            self.put((self.short, 9, 12, 'ZH', MUTED), self.right - size, 24)
        self.rule(46)
        self.y = TOP
        if self.running_transcript:
            self.transcript_labels()

    def transcript_labels(self):
        self.label('时间')
        x = LEFT + 68
        col = (self.right - x - GUTTER) / 2
        if col >= MIN_COLUMN:
            self.label('中文', x=x)
            self.label('English', x=x+col+GUTTER)
        else:
            self.label('中文 / English', x=x)
        self.y += 19
        self.rule(self.y)
        self.y += 7

    def bookmark(self, title, level=1):
        self.toc.append([level, title, self.page.number + 1])

    def add_link(self, rect, *, target=None, href=None, page=None):
        number = self.page.number if page is None else page
        if href and not uri(href):
            raise ValueError(f'Not a public web link: {href!r}')
        self.links.append((number, rect, target, href))

    def label(self, text, *, x=LEFT, y=None, align=False, href=None):
        y = self.y if y is None else y
        size = self.measure(text, 9.5, 'ZH')
        x = x - size if align else x
        self.put((text, 9.5, 14, 'ZH', BLUE if href else MUTED), x, y)
        if href:
            self.add_link(fitz.Rect(x, y, x+size, y+14), href=href)

    @property
    def capacity(self):
        return self.bottom - TOP - (26 if self.running_transcript else 0)

    def ensure(self, height):
        if height > self.capacity:
            raise ValueError('Block must split at a readable boundary.')
        if self.y + height > self.bottom:
            self.new_page()

    def flowing(self, lines, x=LEFT, gap=0, *, keep=True):
        if not lines:
            return
        amount = self.height(lines)
        if keep and amount <= self.capacity and self.y + amount > self.bottom:
            self.new_page()
        for line in lines:
            self.ensure(line[2])
            self.y = self.print_lines([line], x, self.y)
        self.y += gap

    def pair_lines(self, item, cap, styles=TEXT):
        zh, en = bilingual(item)
        left = self.lines(zh, cap, styles[0])
        right = self.lines(en, cap, styles[1], 'EN', EN)
        return left, right

    def stacked(self, item, styles=TEXT, gap=10):
        left, right = self.pair_lines(item, self.span, styles)
        self.flowing(left + right, gap=gap)

    def heading(self, item, following=False):
        left, right = self.pair_lines(item, self.span, HEADING)
        self.ensure(self.height(left + right) + (60 if following else 0))
        self.bookmark(item['zh'])
        self.y = self.print_lines(left + right, LEFT, self.y) + 8

    def align_paragraph(self, item, time=None, *, after_heading=False):
        x = LEFT + 68 if time is not None else LEFT
        col = (self.right - x - GUTTER) / 2
        zh, en = bilingual(item)
        long_token = any(self.measure(word, TEXT[1][0], 'EN') > col for word in en.split())
        side_by_side = col >= MIN_COLUMN and not long_token
        left, right = self.pair_lines(item, col if side_by_side else self.right - x)
        if time is not None and item.get('topic'):
            left_title, right_title = self.pair_lines(item['topic'], col if side_by_side else self.right-x, SMALL)
            left, right = left_title + left, right_title + right
        if not side_by_side:
            left, right = left + right, []
        need = max(self.height(left), self.height(right))
        self.ensure(min(need, 48) if after_heading or need > self.capacity else need)
        if time is not None:
            self.bookmark(f"{time} {item.get('topic', {}).get('zh', '')}".rstrip())
            self.label(time, href=item.get('url'))
        if not side_by_side:
            self.flowing(left, x=x, gap=12, keep=False)
            return
        # On overflow each language continues in its own column.
        columns = [(x, left, 0), (x + col + GUTTER, right, 0)]
        while columns:
            active, ends = [], [self.y]
            for start, lines, offset in columns:
                y = self.y
                while offset < len(lines) and y + lines[offset][2] <= self.bottom:
                    y = self.print_lines([lines[offset]], start, y); offset += 1
                if offset < len(lines):
                    active.append((start, lines, offset))
                ends.append(y)
            if active:
                self.new_page()
            else:
                self.y = max(ends)
            columns = active
        self.y += 12

    def refs(self, links):
        for ref in links:
            if not uri(ref['url']):
                raise ValueError('References require a public web link.')
            for line, _, _, _, _ in self.lines(ref['label'], self.span, FIXED):
                self.ensure(15); self.label(line, href=ref['url']); self.y += 15
        if links:
            self.y += 7

    def cover(self, data):
        self.running_transcript = False
        self.short = self.lines(data['title']['zh'], min(285, self.span-90), (9,12))[0][0]
        self.new_page()
        self.stacked(data['title'], ((27,33),(18,23)), gap=4)
        if data.get('meta'):
            self.flowing(self.lines(data['meta'], self.span, FIXED, color=MUTED), gap=2)
        if source := data.get('source'):
            if uri(source):
                self.ensure(15); self.label('原文 / Source', href=source); self.y += 15
            else:
                self.flowing(self.lines(source, self.span, FIXED, color=MUTED))
        self.y += 14

    def shared(self, block):
        ref, origin = block['label'], block['origin']
        if not ref.strip() or not origin.strip():
            raise ValueError('Technical shared block requires its original reference.')
        if ('asset' in block) == ('text' in block):
            raise ValueError('Shared block requires exactly one of text or asset.')
        caption = self.lines(f'{ref} · {origin}', self.span, FIXED, color=BLUE)
        if 'text' in block:
            lines = self.lines(block['text'], self.span, (11,15), 'CODE' if block.get('format') == 'code' else 'ZH')
            self.ensure(self.height(caption) + 3 + min(60,self.height(lines)))
            self.y = self.print_lines(caption,LEFT,self.y) + 3
            for line in lines:
                self.ensure(line[2]); self.y = self.print_lines([line],LEFT,self.y)
        else:
            path = (self.asset_root / block['asset']).resolve(strict=True)
            if not path.is_relative_to(self.asset_root) or path.suffix.lower() not in ('.png', '.jpg', '.jpeg'):
                raise ValueError('Use a PNG/JPEG inside the edition work directory.')
            image = fitz.Pixmap(str(path))
            w, h = image.width, image.height
            factor = min(self.span/w, (self.bottom-TOP-self.height(caption)-12)/h)
            self.ensure(h*factor + self.height(caption) + 8)
            self.y = self.print_lines(caption,LEFT,self.y) + 3
            self.page.insert_image(fitz.Rect(LEFT, self.y, LEFT+w*factor, self.y+h*factor), pixmap=image)
            self.y += h*factor + 5
        if note := block.get('note'):
            self.stacked(note, SMALL, gap=10)
        else:
            self.y += 10

    def table(self, block):
        columns, rows = block['headers'], block['rows']
        if not isinstance(columns,list) or not columns or not isinstance(rows,list) or not rows or any(
                not isinstance(row,list) or len(row) != len(columns) for row in rows):
            raise ValueError('Expected a rectangular table with headers and rows.')
        if any(not isinstance(cell,(str,int,float,dict)) for row in [columns, *rows] for cell in row):
            raise ValueError('Use a bilingual pair, source text or number for each cell; use an empty string for a blank.')
        cap = self.span / len(columns)
        if cap < 54:
            raise ValueError('Wide table: use fewer source-aligned columns at a time or a legible source image with shared accessible labels.')
        def prepare(row):
            return [sum(self.pair_lines(cell, cap-12, SMALL), []) if isinstance(cell, dict)
                    else self.lines(str(cell), cap-12, SMALL[0]) for cell in row]
        def draw(cells):
            h = max(self.height(c) for c in cells) + 8
            for i, cell in enumerate(cells):
                self.print_lines(cell, LEFT+i*cap+4, self.y+3)
            self.y += h; self.rule(self.y)
        header = prepare(columns)
        header_h = max(self.height(c) for c in header) + 8
        caption = self.lines(' · '.join(str(block[k]) for k in ('label','origin') if block.get(k)),
                             self.span, FIXED, color=BLUE) if block.get('label') or block.get('origin') else []
        max_lines = int((self.capacity - header_h - self.height(caption) - 8) // SMALL[0][1])
        if max_lines < 1:
            raise ValueError('Table heading does not leave room for data.')
        repeat_header = True
        line_height = SMALL[0][1]
        for cells in map(prepare, rows):
            offset, count = 0, max(map(len,cells))
            while offset < count:
                top = header_h + self.height(caption) if repeat_header else 0
                room = int((self.bottom-self.y-top-8) // line_height)
                if room < min(2,count-offset,max_lines) or (offset == 0 and room < count <= max_lines and not repeat_header):
                    self.new_page(); repeat_header = True
                    continue
                if repeat_header:
                    self.y = self.print_lines(caption, LEFT, self.y); caption = []
                    draw(header); repeat_header = False
                draw([cell[offset:offset+room] for cell in cells])
                offset += room
        self.y += 12

    def comparison(self, data):
        groups, scale = data['groups'], data['scale']
        lo, hi = scale['min'], scale['max']
        if not all(type(v) in (int, float) and math.isfinite(v) for v in (lo, hi)) or not lo < hi or not lo <= 0 <= hi or not math.isfinite(hi-lo):
            raise ValueError('Comparison needs an explicit finite scale spanning zero.')
        for g in groups:
            if type(g['rank']) is not int or g['rank'] < 1 or type(g['score']) not in (int, float) or not lo <= g['score'] <= hi:
                raise ValueError('Rank or score outside the source scale.')
        scores = [g['score'] for g in groups]
        if scores not in (sorted(scores), sorted(scores, reverse=True)):
            raise ValueError('Rank rows must follow the source score order.')
        self.heading({'zh':'比较总览','en':'Comparison'}, True)
        score_width = max(self.measure(str(g['score']), 9.5, 'ZH') for g in groups)
        unit_width = self.measure(scale.get('unit',''), 9.5, 'ZH')
        start, end = LEFT+self.span*.49, self.right-max(54, score_width+10, unit_width+10)
        if end-start < max(55, sum(self.measure(str(v),9.5,'ZH') for v in (lo,hi))+8):
            raise ValueError('Numeric labels do not fit the comparison axis; use a table.')
        def point(v):
            return start+(v-lo)/(hi-lo)*(end-start)
        def ticks():
            self.label(str(lo), x=start); self.label(str(hi), x=end, align=True)
            if lo < 0 < hi:
                x = point(0)
                if x - start > self.measure(str(lo),9.5,'ZH')+5 and end - x > self.measure(str(hi),9.5,'ZH')+12:
                    self.label('0', x=x)
            if scale.get('unit'):
                self.label(scale['unit'], x=self.right, align=True)
            self.y += 16
        ticks()
        for g in groups:
            lines = self.lines(g['name']['zh'], start-LEFT-35, SMALL[0]); h = max(self.height(lines), 15)+5
            if self.y+h > self.bottom:
                self.new_page(); ticks()
            self.label(str(g['rank'])); self.print_lines(lines, LEFT+27, self.y)
            y = self.y+8
            self.page.draw_line((start,y),(end,y), color=RULE, width=1)
            if g['score']:
                self.page.draw_line((point(0),y),(point(g['score']),y),color=BLUE,width=5)
            else:
                self.page.draw_circle((point(0),y),1.5,color=BLUE,fill=BLUE)
            self.label(str(g['score']), x=self.right, align=True)
            self.y += h
        self.new_page()
        self.heading({'zh':'明细','en':'Details'}, True)
        for g in groups:
            labels = sum(self.pair_lines(g['name'], self.span-104, SMALL), [])
            reasons = [sum(self.pair_lines(p, self.span, SMALL), []) for p in g.get('reasons', [])]
            head = self.height(labels) + 3
            whole = head + sum(self.height(p)+5 for p in reasons) + 10
            self.ensure(whole if whole <= self.capacity else head+50)
            self.label(str(g['rank'])); self.label(str(g['score']), x=self.right, align=True)
            self.bookmark(g['name']['zh'], 2)
            self.y = self.print_lines(labels, LEFT+40, self.y) + 3
            for p in reasons:
                self.flowing(p, gap=5)
            if self.y < self.bottom:
                self.rule(self.y)
            self.y += 10

    def content(self, data):
        kind = route(data)
        self.cover(data)
        if kind == 'transcript':
            self.ensure(85); self.running_transcript = True; self.transcript_labels()
        if kind == 'comparison':
            self.comparison(data)
        elif kind == 'collection':
            self.collection(data['entries'])
        else:
            previous = -1
            for i, g in enumerate(data['groups']):
                mode = g.get('kind','paragraph')
                after_heading = i > 0 and data['groups'][i-1].get('kind') == 'heading'
                if mode == 'heading':
                    self.heading(g, i+1 < len(data['groups']))
                elif mode == 'shared':
                    self.shared(g)
                elif mode == 'table':
                    self.table(g)
                elif mode == 'turn':
                    sec = g['at']
                    if type(sec) is not int or sec < 0 or sec < previous:
                        raise ValueError('Transcript time anchors must be ordered nonnegative seconds.')
                    previous = sec
                    time = f'{sec//60:02}:{sec%60:02}'
                    source = data.get('source','')
                    video = youtube_id(source) if uri(source) else ''
                    if re.fullmatch(r'[A-Za-z0-9_-]{11}', video):
                        # Link only to the already verified version used for these turn timings.
                        g = dict(g, url=f'https://www.youtube.com/watch?v={video}&t={sec}s')
                    elif g.get('url') and not uri(source):
                        raise ValueError('Local transcripts cannot provide remote playback links.')
                    self.align_paragraph(g, f'~ {time}' if g.get('approximate') else time, after_heading=after_heading)
                else:
                    self.align_paragraph(g, after_heading=after_heading)
                self.refs(g.get('refs', []))

    def collection(self, entries):
        self.heading({'zh':'目录','en':'Contents'}, True)
        pending, section = [], None
        for entry in entries:
            route(entry)
            lines = sum(self.pair_lines(entry['title'], self.span-99, SMALL), [])
            if entry.get('section') != section:
                section = entry.get('section')
                if section:
                    heading = sum(self.pair_lines(section, self.span, SMALL), [])
                    self.ensure(self.height(heading) + self.height(lines) + 17)
                    self.y = self.print_lines(heading,LEFT,self.y) + 6
            self.ensure(self.height(lines)+11)
            page, y = self.page.number, self.y
            self.y = self.print_lines(lines, LEFT, y) + 8
            rect = fitz.Rect(LEFT, y, self.right-100, self.y-5)
            if uri(entry.get('source','')):
                self.label('原文', x=self.right-48, y=y, align=True, href=entry['source'])
            pending.append((page,y,rect,entry))
        for page, y, rect, entry in pending:
            target = len(self.doc)
            self.page = self.doc[page]
            self.label(str(target+1), x=self.right,y=y,align=True)
            self.add_link(rect,target=target,page=page)
            self.add_link(fitz.Rect(self.right-31,y,self.right,y+15),target=target,page=page)
            toc_start = len(self.toc)
            self.content(entry)
            self.toc[toc_start:] = [[1,entry['title']['zh'],target+1]] + [
                [level+1, title, n] for level, title, n in self.toc[toc_start:]]

    def render(self):
        self.content(self.data)
        for page in self.doc:
            self.page = page
            self.rule(self.h-49)
            self.label(f'{page.number+1} / {len(self.doc)}', x=self.right,y=self.h-39,align=True)
        expected_links = [[] for _ in self.doc]
        for number, rect, target, href in self.links:
            if href:
                link = dict(kind=fitz.LINK_URI, uri=href)
                key = ('uri',href)
            else:
                link = dict(kind=fitz.LINK_GOTO, page=target, to=fitz.Point(LEFT,45))
                key = ('page',target)
            self.doc[number].insert_link(dict(link, **{'from':rect})); expected_links[number].append(key)
        if self.toc:
            self.doc.set_toc(self.toc)
        self.doc.set_metadata({'title':' / '.join(bilingual(self.data['title'])), 'subject':self.data.get('source','')})
        payload = self.doc.tobytes(garbage=4,deflate=True)
        with fitz.open(stream=payload,filetype='pdf') as check:
            if check.get_toc() != self.toc or len(check) != len(self.expected):
                raise ValueError('PDF page or bookmark readback mismatch.')
            for pg, lines, links in zip(check, self.expected, expected_links):
                # PDF may group adjacent spans; compare insertion order, not geometry sort.
                if normalize(pg.get_text()) != normalize(''.join(lines)):
                    raise ValueError(f'PDF text readback mismatch on page {pg.number+1}.')
                actual = [('uri',l['uri']) if l['kind']==fitz.LINK_URI else ('page',l.get('page')) for l in pg.get_links()]
                if actual != links:
                    raise ValueError(f'PDF link readback mismatch on page {pg.number+1}.')
        return payload


def render(data, output, *, asset_root=None, page_size=A4):
    edition = Edition(data,page_size,(asset_root or Path.cwd()).resolve())
    try:
        payload = edition.render()
        with output.open('xb') as file:
            file.write(payload)
        return len(edition.expected)
    finally:
        edition.doc.close()


if __name__ == '__main__':
    if len(sys.argv) != 3:
        sys.exit('usage: render_edition.py edition.json output.pdf')
    source = Path(sys.argv[1]).resolve()
    data = json.loads(source.read_text(encoding='utf-8'))
    pages = render(data,Path(sys.argv[2]),asset_root=source.parent)
    print(f'{route(data)} · {pages} pages')
