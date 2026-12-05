"""Compare the visible text of cited pages. Changes are leads for editorial review."""
import hashlib
import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.request import Request, urlopen

from lxml import html
from data import MARKETS

sources = {}
for market, (_, _, questions) in MARKETS.items():
    for kind, _, _, _, url, _ in questions:
        sources.setdefault(url, []).append(f'{market}/{kind}')

def fingerprint(url):
    with urlopen(Request(url, headers={'User-Agent': 'CarnetListo editorial source check'}), timeout=20) as response:
        payload = response.read(16_000_001)
    if len(payload) > 16_000_000:
        raise ValueError('resource exceeds 16 MB')
    if not payload.startswith(b'%PDF'):
        document = html.fromstring(payload)
        for element in document.xpath('//script|//style|//nav|//header|//footer'):
            element.drop_tree()
        primary = document.xpath('//main|//article') or [document]
        payload = ' '.join(primary[0].text_content().split()).encode()
    return hashlib.sha256(payload).hexdigest()

baseline = Path('.source-check/baseline.json')
previous = json.loads(baseline.read_text()) if baseline.exists() else {}
current = {}
def check(url):
    try:
        digest = fingerprint(url)
        status = 'baseline' if url not in previous else 'unchanged' if previous[url] == digest else 'review'
        return url, digest, status
    except Exception as error:
        return url, previous.get(url), f'unavailable ({type(error).__name__})'

with ThreadPoolExecutor(max_workers=3) as pool:
    for url, digest, status in pool.map(check, sources):
        if digest:
            current[url] = digest
        if status != 'unchanged':
            print(f'- {status} · {url} · {", ".join(sources[url])}')
baseline.parent.mkdir(exist_ok=True)
baseline.write_text(json.dumps(current, sort_keys=True))
