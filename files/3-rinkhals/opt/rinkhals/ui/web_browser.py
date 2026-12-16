"""Lightweight web reader for the Rinkhals Custom touchscreen.

This is deliberately NOT a full browser engine: the printer CPU/RAM cannot
run Chromium/WebKit, JavaScript, CSS layout or video. It fetches a page
with urllib (size/time capped), extracts readable blocks (title, headings,
paragraphs, list items, links, images) with html.parser and returns them
for the LVGL screen to render as wrapped labels and tappable link buttons.
No JavaScript is executed, no cookies are stored, forms are not submitted.
"""

import re
import ssl
import urllib.error
import urllib.parse
import urllib.request
from html.parser import HTMLParser

MAX_BYTES = 512 * 1024
MAX_BLOCKS = 300
MAX_TEXT = 2000
TIMEOUT = 15
USER_AGENT = 'RinkhalsCustom-Web/1.0 (printer touchscreen reader)'

BOOKMARKS = [
    ('Rinkhals Custom (GitHub)', 'https://github.com/zylet-1/Rinkhals'),
    ('Rinkhals upstream', 'https://github.com/rinkhals-community/Rinkhals'),
    ('Mainsail (this printer)', 'http://127.0.0.1:4409/'),
    ('Example page', 'https://example.com/'),
]

_SKIP_TAGS = {'script', 'style', 'noscript', 'svg', 'iframe', 'form',
              'button', 'select', 'textarea', 'input', 'nav', 'footer'}
_BLOCK_TAGS = {'p', 'li', 'div', 'section', 'article', 'blockquote',
               'pre', 'td', 'th', 'figcaption', 'summary'}
_HEADING_TAGS = {'h1', 'h2', 'h3', 'h4', 'h5', 'h6'}


def normalize_url(text):
    """Turn user input into a URL. Bare words become a DuckDuckGo search."""
    text = (text or '').strip()
    if not text:
        return BOOKMARKS[0][1]
    if ' ' in text or ('.' not in text and '/' not in text and ':' not in text):
        return 'https://html.duckduckgo.com/html/?q=' + urllib.parse.quote_plus(text)
    if not re.match(r'^[a-zA-Z][a-zA-Z0-9+.-]*://', text):
        text = 'https://' + text
    return text


class _Reader(HTMLParser):
    def __init__(self, base_url):
        super().__init__(convert_charrefs=True)
        self.base_url = base_url
        self.title = ''
        self.blocks = []
        self._skip = 0
        self._capture = None      # ('title'|'heading'|'text'|'link', href)
        self._buf = []

    def _flush(self):
        if not self._capture:
            return
        kind, href = self._capture
        text = ' '.join(''.join(self._buf).split())[:MAX_TEXT]
        self._capture = None
        self._buf = []
        if not text:
            return
        if kind == 'title':
            self.title = text
        elif len(self.blocks) < MAX_BLOCKS:
            block = {'type': kind, 'text': text}
            if href:
                block['href'] = href
            # Avoid immediate duplicates (nested div/p with same text)
            if not self.blocks or self.blocks[-1] != block:
                self.blocks.append(block)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag in _SKIP_TAGS:
            self._skip += 1
            return
        if self._skip:
            return
        if tag == 'title':
            self._flush()
            self._capture = ('title', None)
            self._buf = []
        elif tag in _HEADING_TAGS:
            self._flush()
            self._capture = ('heading', None)
            self._buf = []
        elif tag == 'a' and attrs.get('href'):
            href = urllib.parse.urljoin(self.base_url, attrs['href'])
            if href.startswith(('http://', 'https://')):
                self._flush()
                self._capture = ('link', href)
                self._buf = []
        elif tag == 'img':
            src = attrs.get('src') or ''
            if src and not src.startswith('data:'):
                self._flush()
                alt = (attrs.get('alt') or 'image').strip()[:200]
                if len(self.blocks) < MAX_BLOCKS:
                    self.blocks.append({
                        'type': 'image', 'text': alt,
                        'href': urllib.parse.urljoin(self.base_url, src),
                    })
        elif tag in _BLOCK_TAGS or tag == 'br':
            self._flush()
            if tag != 'br':
                self._capture = ('text', None)
                self._buf = []

    def handle_endtag(self, tag):
        if tag in _SKIP_TAGS:
            if self._skip:
                self._skip -= 1
            return
        if self._skip:
            return
        if tag in _HEADING_TAGS or tag in _BLOCK_TAGS or tag in ('title', 'a'):
            self._flush()

    def handle_data(self, data):
        if self._skip:
            return
        if self._capture is None and data.strip():
            self._capture = ('text', None)
            self._buf = []
        if self._capture is not None:
            self._buf.append(data)


def parse_page(html, base_url):
    reader = _Reader(base_url)
    try:
        reader.feed(html)
        reader.close()
    except Exception:
        pass
    reader._flush()
    blocks = [b for b in reader.blocks if len(b['text']) > 1 or b['type'] == 'link']
    return {'title': reader.title, 'url': base_url, 'blocks': blocks[:MAX_BLOCKS]}


def fetch_page(url):
    """Fetch and parse a page. Returns dict with title/url/blocks or error."""
    url = normalize_url(url)
    request = urllib.request.Request(url, headers={'User-Agent': USER_AGENT})
    try:
        with urllib.request.urlopen(request, timeout=TIMEOUT) as response:
            final_url = response.geturl()
            content_type = (response.headers.get('Content-Type') or '').lower()
            raw = response.read(MAX_BYTES + 1)
    except (urllib.error.URLError, ssl.SSLError, OSError, ValueError) as ex:
        return {'title': '', 'url': url, 'blocks': [], 'error': str(ex)}
    truncated = len(raw) > MAX_BYTES
    raw = raw[:MAX_BYTES]
    if 'image/' in content_type:
        return {'title': 'Image', 'url': final_url,
                'blocks': [{'type': 'image', 'text': final_url, 'href': final_url}]}
    charset = 'utf-8'
    match = re.search(r'charset=([\w-]+)', content_type)
    if match:
        charset = match.group(1)
    try:
        html = raw.decode(charset, errors='replace')
    except (LookupError, UnicodeDecodeError):
        html = raw.decode('utf-8', errors='replace')
    if 'text/html' not in content_type and '<html' not in html[:2000].lower():
        text = html.strip()[:20000]
        return {'title': final_url, 'url': final_url,
                'blocks': [{'type': 'text', 'text': text[i:i + MAX_TEXT]}
                           for i in range(0, len(text), MAX_TEXT)][:MAX_BLOCKS]}
    page = parse_page(html, final_url)
    if truncated:
        page['blocks'].append({'type': 'text',
                                'text': '(page truncated: reader limit reached)'})
    if not page['blocks']:
        page['blocks'] = [{'type': 'text',
                           'text': 'No readable text found. This page probably '
                                   'needs JavaScript, which the printer reader '
                                   'does not run.'}]
    return page
