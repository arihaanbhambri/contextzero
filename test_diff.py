import json
import subprocess
import sys
import unittest

from contextzero import compare_lines, compare_logs


class LineDiff(unittest.TestCase):
    a = 'error CS0246: Missing Cart'
    b = 'error CS0246: Missing User'

    def test_swap(self):
        self.assertEqual(compare_logs(self.a, self.b), [])
        rows = compare_lines(self.a, self.b)
        self.assertEqual([r['delta'] for r in rows], [1, -1])
        self.assertNotIn('Cart', str(rows))
        self.assertNotIn('User', str(rows))

    def test_moved(self):
        self.assertEqual(compare_lines(self.a, 'start\n  '+self.a+'  '), [])

    def test_color(self):
        self.assertEqual(compare_lines(self.a, '\033[31m'+self.a+'\033[0m'), [])

    def test_repeated(self):
        twice = self.a+'\n'+self.a
        self.assertEqual(compare_lines(self.a, twice)[0]['delta'], 1)
        self.assertEqual(compare_lines(self.a, twice, unique=True), [])

    def test_filter(self):
        rows = compare_lines('', 'warning CS8602: null\n'+self.a, errors_only=True)
        self.assertEqual([r['first'] for r in rows], [2])

    def test_empty(self):
        self.assertEqual(compare_lines('', ''), [])

    def test_cli(self):
        result = subprocess.run([sys.executable, 'contextzero.py', 'diff',
                                 'previous.log', 'sample.log', '--fail-on-new',
                                 '--format', 'json'], capture_output=True, text=True)
        self.assertEqual(result.returncode, 1)
        self.assertEqual(json.loads(result.stdout)['changes'][0]['first'], 4)
        self.assertNotIn('Widget', result.stdout)
