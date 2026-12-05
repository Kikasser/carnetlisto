"""Stage source rows for editorial review. Input files stay outside the published site."""
import argparse
import csv
import hashlib
import json
from pathlib import Path
from lxml import etree, html

def table(rows):
    rows = iter(rows)
    headers = [str(x or '').strip() for x in next(rows, ())]
    if not headers or '' in headers or len(headers) != len(set(headers)):
        raise ValueError('Unique, non-empty column headers are required')
    for row in rows:
        if not any(x is not None and x != '' for x in row):
            continue
        if len(row) != len(headers):
            raise ValueError('Column count differs from header')
        yield dict(zip(headers, row))

def read_rows(path):
    suffix = path.suffix.lower()
    if suffix == '.csv':
        with path.open(encoding='utf-8-sig', newline='') as stream:
            yield from table(csv.reader(stream))
    elif suffix == '.xlsx':
        from openpyxl import load_workbook
        book = load_workbook(path, read_only=True, data_only=True)
        try:
            for sheet in book.worksheets:
                if sheet.sheet_state == 'visible':
                    for row in table(sheet.values):
                        yield {'sheet': sheet.title, 'fields': row}
        finally:
            book.close()
    elif suffix == '.json':
        rows = json.loads(path.read_text(encoding='utf-8-sig'))
        rows = rows.get('questions') if isinstance(rows, dict) else rows
        if not isinstance(rows, list) or not all(isinstance(row, dict) for row in rows):
            raise ValueError('Expected an array of objects or an object containing questions')
        yield from rows
    elif suffix == '.xml':
        parser = etree.XMLParser(resolve_entities=False, no_network=True)
        root = etree.parse(path, parser)
        for item in root.xpath('//*[local-name()="question"]'):
            yield {'xml': etree.tostring(item, encoding='unicode', with_tail=False)}
    elif suffix in ('.html', '.htm'):
        document = html.parse(str(path))
        for node in document.xpath('//table[not(ancestor::table)]'):
            rows = ([cell.text_content().strip() for cell in tr.xpath('./td|./th')]
                    for tr in node.xpath('./tr|./thead/tr|./tbody/tr'))
            yield from table(rows)
    elif suffix == '.pdf':
        from pypdf import PdfReader
        for index, page in enumerate(PdfReader(path).pages, 1):
            yield {'page': index, 'text': page.extract_text() or '', 'requires_layout_review': True}
    else:
        raise ValueError('Expected CSV, XLSX, JSON, XML, HTML or PDF')

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input', type=Path)
    parser.add_argument('--source', required=True)
    parser.add_argument('--market', required=True)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    if not args.source.startswith('https://'):
        parser.error('Use the official HTTPS source URL')
    rows = list(read_rows(args.input))
    if not rows:
        parser.error('No records found')
    fingerprint = hashlib.sha256(args.input.read_bytes()).hexdigest()
    unique = {}
    for index, row in enumerate(rows, 1):
        key = json.dumps(row, sort_keys=True, ensure_ascii=False, default=str)
        entry = unique.setdefault(key, {'source_rows': [], 'raw': row})
        entry['source_rows'].append(index)
    data = {'source': args.source, 'market': args.market, 'source_sha256': fingerprint,
            'status': 'pending_review', 'rights': 'unconfirmed', 'source_rows': len(rows),
            'records': list(unique.values())}
    # A failed extraction never replaces a previously reviewed file.
    with args.out.open('x', encoding='utf-8') as output:
        json.dump(data, output, ensure_ascii=False, indent=2, default=str)

if __name__ == '__main__':
    main()
