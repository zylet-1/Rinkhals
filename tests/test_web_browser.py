import importlib.util
import unittest
from pathlib import Path

MODULE_PATH = Path(__file__).resolve().parents[1] / (
    'files/3-rinkhals/opt/rinkhals/ui/web_browser.py'
)
spec = importlib.util.spec_from_file_location('testsupport.web_browser', MODULE_PATH)
web = importlib.util.module_from_spec(spec)
spec.loader.exec_module(web)


class NormalizeUrlTests(unittest.TestCase):
    def test_bare_domain_gets_https(self):
        self.assertEqual(web.normalize_url('example.com'), 'https://example.com')

    def test_words_become_search(self):
        self.assertTrue(web.normalize_url('geometry dash').startswith(
            'https://html.duckduckgo.com/html/?q='))

    def test_local_http_kept(self):
        self.assertEqual(web.normalize_url('http://127.0.0.1:4409/'),
                         'http://127.0.0.1:4409/')


class ParsePageTests(unittest.TestCase):
    def test_extracts_blocks_and_skips_scripts(self):
        page = web.parse_page(
            '<html><head><title>Hi</title></head><body>'
            '<h1>Head</h1><p>Para one.</p>'
            '<a href="/next">Next page</a>'
            '<img src="a.png" alt="Pic">'
            '<script>evil()</script></body></html>',
            'https://example.com/dir/')
        self.assertEqual(page['title'], 'Hi')
        types = [b['type'] for b in page['blocks']]
        self.assertEqual(types, ['heading', 'text', 'link', 'image'])
        self.assertEqual(page['blocks'][2]['href'], 'https://example.com/next')
        self.assertNotIn('evil', str(page['blocks']))


if __name__ == '__main__':
    unittest.main()
