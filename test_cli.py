import unittest
import contextzero as cz

class Triage(unittest.TestCase):
    def test_literal(self):
        out = cz.triage('configXini\nCONFIG.ini\nok', context=0, find='config.ini')
        self.assertIn('2 | CONFIG.ini',out)
        self.assertNotIn('1 |',out)
        self.assertNotIn('3 |',out)

    def test_neighbors(self):
        out = cz.triage('a\nb\nERROR\nc\nd',context=2)
        self.assertIn('1 | a',out)
        self.assertIn('5 | d',out)

    def test_budget(self):
        self.assertLessEqual(len(cz.triage('ERROR\n'*500,256,context=20)),256)

    def test_mask(self):
        self.assertNotIn('hidden',cz.triage('ERROR password=hidden'))

    def test_repeated(self):
        self.assertLess(len(cz.pack_log('build\n'*100).text),600)

import json
import subprocess
import sys
from pathlib import Path


class Report(unittest.TestCase):
    def run_cli(self, text, *args):
        return subprocess.run([sys.executable, str(Path(cz.__file__)), 'report', '-', *args],
                              input=text, capture_output=True, timeout=10)

    def test_formats(self):
        cases = {
            '##vso[task.logissue type=warning;code=NU1605;]conflict': ('warning','NU1605'),
            '##[error]error MSB4019: missing': ('error','MSB4019'),
            '::error file=x.ts,line=1::TS2307': ('error','TS2307'),
            'AADSTS700016: application not found': ('error','AADSTS700016'),
            'ValueError: invalid': ('error','OTHER'),
            '0 errors, 0 warnings': None,
            '0 failed, 4 passed': None,
            '0 warning CS8602': ('warning','CS8602'),
            'normal output': None,
        }
        for text, expected in cases.items():
            with self.subTest(text=text):
                self.assertEqual(cz.classify(text),expected)

    def test_counts(self):
        report = cz.diagnostic_report('error CS0246\nok\nerror CS0246')
        self.assertEqual(report['groups'],[dict(severity='error',code='CS0246',first=1,last=3,count=2)])

    def test_encoding(self):
        for enc in ['utf-16','utf-8-sig','utf-8']:
            raw = 'start\r\n\x1b[31merror CS0246\x1b[0m'.encode(enc)
            r = self.run_cli(raw,'--format','json')
            self.assertEqual(json.loads(r.stdout)['groups'][0]['first'],2)

    def test_no_raw_data(self):
        raw = b'##vso[task.logissue type=error;]secret@example.org /home/user password=hunter2'
        for fmt in ['text','json']:
            r = self.run_cli(raw, '--format',fmt)
            self.assertEqual(r.returncode,0)
            for value in (b'##vso',b'example.org',b'hunter2',b'/home'):
                self.assertNotIn(value,r.stdout)

    def test_policy(self):
        for raw, level, code in [(b'warning','error',0),(b'warning','warning',1),
                                 (b'error','warning',1),(b'error','error',1),
                                 (b'OK','warning',0),(b'error','never',0)]:
            self.assertEqual(self.run_cli(raw,'--fail-on',level).returncode,code)

    def test_binary(self):
        self.assertEqual(self.run_cli(b'a\x00b').returncode,2)

    def test_overflow(self):
        report = cz.diagnostic_report('\n'.join(f'error CS{i}' for i in range(1000,1600)))
        self.assertEqual(len(report['groups']),501)
        self.assertEqual(report['totals']['error'],600)

    def test_cloud_credentials(self):
        for s in ['AccountKey=hidden;', '?sig=hidden', '{"client_secret":"hidden"}',
                  '-----BEGIN PRIVATE KEY-----\nhidden', 'Authorization: Bearer hidden']:
            self.assertNotIn('hidden',cz.redact(s))

    def test_key_lines(self):
        text = '-----BEGIN PRIVATE KEY-----\nabc\n-----END PRIVATE KEY-----\nERROR'
        self.assertIn('4 | ERROR',cz.triage(text))

class Compare(unittest.TestCase):
    def test_msbuild_totals(self):
        for line in [' 0 Error(s)', '0 Warning(s)', '  19 Error(s)', '0 errors']:
            self.assertIsNone(cz.classify(line))

    def test_warning_with_error_in_body(self):
        self.assertEqual(cz.classify('##[warning]error rate high')[0],'warning')

    def test_removed(self):
        row, = cz.compare_logs('error CS0246', '')
        self.assertEqual((row['delta'],row['first']),(-1,None))

    def test_same_counts(self):
        self.assertEqual(cz.compare_logs('warning NU1605 old','warning NU1605 new'),[])

    def test_overflow(self):
        with self.assertRaises(ValueError):
            cz.compare_logs('', '\n'.join(f'error CS{i}' for i in range(1000,1510)))

    def test_sample(self):
        root = Path(__file__).resolve().parent
        result = subprocess.run([sys.executable, str(Path(cz.__file__)), 'compare',
                                 str(root/'previous.log'),str(root/'sample.log'),
                                 '--format','json','--fail-on-increase'],
                                capture_output=True, timeout=10)
        self.assertEqual(result.returncode,1)
        row, = json.loads(result.stdout)['changes']
        self.assertEqual((row['code'],row['delta'],row['first']),('CS0246',2,4))
