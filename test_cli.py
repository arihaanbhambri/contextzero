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
