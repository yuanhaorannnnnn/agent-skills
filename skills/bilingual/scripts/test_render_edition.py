import tempfile
import unittest
from pathlib import Path

import fitz

from render_edition import render, route


def pair(zh, en, **rest):
    return dict(zh=zh, en=en, **rest)


def block(kind, **rest):
    return dict(kind=kind, **rest)


def word(doc, text):
    for pg in doc:
        for item in pg.get_text('words'):
            if text == item[4]:
                return pg.number, *item[:4]
    raise AssertionError(f'Missing word {text}')


class ReadingLayouts(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.title = pair('样张', 'Example')

    def pdf(self, *, width=595.28, stem='reading', **data):
        data.setdefault('title', self.title)
        path = self.root / f'{stem}.pdf'
        render(data,path,asset_root=self.root,page_size=(width,841.89))
        doc = fitz.open(path)
        self.addCleanup(doc.close)
        return doc

    def test_article_paragraph_alignment_and_narrow_fallback(self):
        paragraphs = [pair('段落甲段落继续', 'Alpha text that flows in its own column.'),
                      pair('段落乙', 'Beta text.')]
        for width, name in [(595.28,'wide'),(395,'narrow')]:
            d = self.pdf(width=width,stem=name,groups=paragraphs)
            for zh,en in [('段落甲段落继续','Alpha'),('段落乙','Beta')]:
                left,right = word(d,zh),word(d,en)
                if name == 'wide':
                    self.assertGreater(right[1]-left[1],200)
                    self.assertLess(abs(right[2]-left[2]),4)
                else:
                    self.assertAlmostEqual(left[1],right[1],delta=1)
                    self.assertGreater(right[2],left[2])

    def test_one_long_paragraph_can_continue_without_losing_either_language(self):
        d = self.pdf(groups=[pair('长段落内容' * 240 + '中文末尾', 'Long text ' * 260 + 'EnglishEnding')])
        self.assertGreater(len(d),1)
        full = ''.join(p.get_text() for p in d)
        self.assertEqual(''.join(full.split()).count('中文末尾'),1)
        self.assertEqual(full.count('EnglishEnding'),1)

    def test_technical_shares_objects_and_table_without_chart(self):
        img = fitz.Pixmap(fitz.csRGB,fitz.IRect(0,0,300,80),False)
        img.clear_with(247); img.save(self.root/'figure.png')
        source = 'https://example.org/manual.pdf'
        groups = [pair('请核对图与表。','Check the figure and table.'),
                  block('shared',label='图 2 / Fig. 2',origin='p. 13',asset='figure.png',
                        note=pair('图注','Figure caption'),refs=[dict(label='原页',url=source+'#page=13')]),
                  block('shared',label='式 1 / Eq. 1',origin='p. 14',text='v = r * i'),
                  block('shared',label='代码 / Code',origin='p. 14',text='if ready:\n    return TOKEN',format='code'),
                  block('table',label='表 3 / Table 3',origin='p. 14',
                        headers=[pair('名称','Name'),pair('值','Value')],rows=[['RowA',37],['RowB',42]])]
        self.assertEqual(route(dict(groups=groups)),'technical')
        d = self.pdf(source=source,groups=groups)
        text = ''.join(p.get_text() for p in d)
        for entry in ('v = r * i','return TOKEN','37','42'):
            self.assertEqual(text.count(entry),1)
        self.assertEqual(sum(len(p.get_images()) for p in d),1)
        self.assertNotIn('Comparison',text)
        self.assertTrue(any(l.get('uri')==source+'#page=13' for p in d for l in p.get_links()))

    def test_transcript_time_targets_same_version_and_local_has_no_link(self):
        groups = [pair('你好','Hello',kind='turn',at=661),
                  pair('继续','Continuing',kind='turn',at=665,approximate=True)]
        d = self.pdf(source='https://youtu.be/Qe9d9dWyED0',groups=groups)
        self.assertEqual([l['uri'] for l in d[0].get_links()], [
            'https://youtu.be/Qe9d9dWyED0','https://www.youtube.com/watch?v=Qe9d9dWyED0&t=661s',
            'https://www.youtube.com/watch?v=Qe9d9dWyED0&t=665s'])
        self.assertIn('~ 11:05',d[0].get_text())
        local = self.pdf(stem='local',source='local audio.wav',groups=groups)
        self.assertFalse(local[0].get_links())

    def test_local_transcript_rejects_unverified_remote_link(self):
        with self.assertRaisesRegex(ValueError,'Local transcripts'):
            self.pdf(source='local.wav',groups=[pair('你好','Hello',kind='turn',at=11,url='https://example.org/unrelated')])

    def test_long_table_row_continues_with_repeated_header(self):
        groups = [block('table',label='表 / Table',origin='p. 3',headers=['Column','Count'],
                        rows=[[('Line\n'*75)+'Ending',12]])]
        doc = self.pdf(groups=groups)
        self.assertGreater(len(doc),1)
        self.assertTrue(all('Column' in page.get_text() for page in doc))
        self.assertEqual(''.join(page.get_text() for page in doc).count('Ending'),1)

    def test_collection_actual_destinations_and_entry_layouts(self):
        entries = [dict(title=pair('文章','Article'),source='https://example.org/article',groups=[pair('内容','Content')]),
                   dict(title=pair('访谈','Interview'),source='https://youtu.be/Qe9d9dWyED0',
                        section=pair('音视频','Media'),groups=[pair('你好','Hello',kind='turn',at=661)])]
        d = self.pdf(entries=entries)
        self.assertEqual(len(d),3)
        links = d[0].get_links()
        self.assertEqual([l['page'] for l in links if l['kind']==fitz.LINK_GOTO], [1,1,2,2])
        self.assertEqual([l['uri'] for l in links if l['kind']==fitz.LINK_URI], [e['source'] for e in entries])
        self.assertIn('Article',d[1].get_text())
        self.assertIn('11:01',d[2].get_text())

    def test_comparison_uses_one_scale_and_equal_geometry_for_ties(self):
        groups = [block('rank',rank=i+1,score=value,name=pair('评分','Entry'),reasons=[pair('理由','Reason')])
                  for i,value in enumerate([0,10,10,20])]
        self.assertEqual(route(dict(groups=groups,scale={'min':0,'max':100})),'comparison')
        d = self.pdf(groups=groups,scale={'min':0,'max':100})
        bars = [p['rect'].width for p in d[0].get_drawings() if p['width']==5]
        self.assertEqual(len(bars),3)
        self.assertAlmostEqual(bars[0],bars[1],places=4)
        self.assertAlmostEqual(bars[2],2*bars[1],places=3)
        self.assertEqual(d[1].get_text().count('Reason'),4)
        with self.assertRaisesRegex(ValueError,'scale'):
            self.pdf(stem='bad',groups=groups,scale={'min':0,'max':15})
        self.assertFalse((self.root/'bad.pdf').exists())
        with self.assertRaisesRegex(ValueError,'finite scale'):
            self.pdf(stem='overflow',groups=groups,scale={'min':-1e308,'max':1e308})


if __name__ == '__main__':
    unittest.main()
