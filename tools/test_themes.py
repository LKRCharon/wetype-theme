import json
import tempfile
import unittest
from pathlib import Path
from add_theme import PALETTE, add, expand, contrast


class Themes(unittest.TestCase):
    draft = dict(id='oceanMist',main='#245FD1',dark='#2563EB',light='#93C5FD',
                 bright='#548BF1',deep='#1E3A8A',pale='#EFF6FF',voice='#008DFF')

    def test_submission(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder)/'theme-palettes.js'
            path.write_bytes(PALETTE.read_bytes())
            add(self.draft, path)
            with self.assertRaises(ValueError):
                add(self.draft, path)
            saved = json.loads(path.read_text().split('=',1)[1].strip()[:-1])
            self.assertEqual(saved['oceanMist']['primary'],'#245FD1')

    def test_rejects_non_colors_and_low_contrast(self):
        for change in [dict(id='../test'),dict(voice='#11ACDE'),dict(main='#AAAAAA'),
                       dict(dark='#101010'),dict(nativeMenuArm64=[]),dict(deep='#FFFFFF')]:
            with self.subTest(change=change), self.assertRaises(ValueError):
                expand(dict(self.draft, **change))

    def test_candidates(self):
        data = json.loads(PALETTE.read_text().split('=',1)[1].strip()[:-1])
        for name,t in data.items():
            if name in ('macBlue','rosePink','wechatGreen','svgCounts'):
                continue
            with self.subTest(name=name):
                self.assertNotIn('nativeMenuArm64',t)
                self.assertEqual(expand({k:v for k,v in dict(t,id=name).items()
                                         if k not in ('label','description')}), t)
                for color in (t['primary'],t['accent'],t['darkAccent']):
                    self.assertGreaterEqual(contrast(color,'#FFFFFF'),4.5)
                    self.assertGreaterEqual(contrast(color,'#151515'),3)

    def test_only_five_roles_needed(self):
        profile = expand(dict(id='oceanMist',primary='#245FD1',accent='#0068C9',
                              darkAccent='#2563EB',highlight='#93C5FD',paleBackground='#EFF6FF'))
        self.assertEqual(profile['accent'],'#0068C9')
        self.assertNotEqual(profile['primary'],profile['accent'])
        self.assertEqual(profile['voiceStart'][:3],'#00')
        self.assertNotEqual(profile['bright'],profile['deep'])
