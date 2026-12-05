import json
from datetime import date
from pathlib import Path

ROOT = Path(__file__).parent

def load_banks():
    ids = set()
    result = {}
    for path in sorted((ROOT / 'banks').glob('*/*.json')):
        for q in json.loads(path.read_text()):
            if q['id'] in ids:
                raise ValueError(f"Duplicate question ID {q['id']}")
            ids.add(q['id'])
            if q['validation'] != 'verified' or q['currency'] != 'current':
                continue
            if q['market'] != path.parent.name or q['jurisdiction'] != q['market']:
                raise ValueError(f"Jurisdiction mismatch in {path}")
            if q['origin'] not in {'official','original'} or not q['license']:
                raise ValueError(f"Missing origin or licence in {path}")
            if q['origin'] == 'official' and not q.get('commercial_permission_url','').startswith('https://'):
                raise ValueError(f"Missing commercial permission evidence in {path}")
            if q['media']:
                raise ValueError(f"Media requires an approved renderer and asset rights in {path}")
            if not q['source_url'].startswith('https://') or not all(q[key] for key in (
                'reference','topic','subtopic','explanation','permit_codes','exam','difficulty','country')):
                raise ValueError(f"Missing source or classification in {path}")
            date.fromisoformat(q['reviewed'])
            if q['effective_from'] and date.fromisoformat(q['effective_from']) > date.today():
                continue
            options, answers = q['options'], q['answers']
            if (q['format'] not in {'single','true-false'} or len(answers) != 1 or
                    len(set(options)) != len(options) or len(options) < 2 or answers[0] not in options):
                raise ValueError(f"Unsupported answer format in {path}")
            result.setdefault(q['market'], []).append((
                q['prompt'], answers[0], [v for v in options if v != answers[0]], q['vehicles'],
                q['source_url'], q['reference']))
    return result
