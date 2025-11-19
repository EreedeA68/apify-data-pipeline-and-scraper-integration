"""
Post-process mapping_preview.json to replace numeric or unhelpful short tokens
with better tokens extracted from the original example file contents or actor slug.

Usage:
  python scripts/fix_numeric_tokens.py
This will overwrite `scripts/mapping_preview.json` with corrected `new_name` entries.
"""
import json
import os
import re
from urllib.parse import urlparse
from urllib.parse import parse_qs

ROOT = os.path.dirname(os.path.dirname(__file__))
MAPPING = os.path.join(ROOT, 'scripts', 'mapping_preview.json')

def sanitize_token(s: str, maxlen=40):
    s = s.lower()
    s = re.sub(r"https?://", '', s)
    s = s.replace('_', ' ')
    s = re.sub(r'[^a-z0-9\s\-]', ' ', s)
    s = re.sub(r'\s+', '-', s.strip())
    s = re.sub(r'-+', '-', s)
    if len(s) > maxlen:
        return s[:maxlen].rstrip('-')
    return s or 'example'


def extract_first_url_value(obj):
    # recursively search for first URL-like string in a JSON object
    if isinstance(obj, str):
        if obj.startswith('http'):
            return obj
        return None
    if isinstance(obj, list):
        for it in obj:
            if isinstance(it, dict):
                for k in ('url','startUrl','directUrl','link'):
                    if k in it and isinstance(it[k], str) and it[k].startswith('http'):
                        return it[k]
            if isinstance(it, str) and it.startswith('http'):
                return it
            # recurse
            res = extract_first_url_value(it)
            if res:
                return res
    if isinstance(obj, dict):
        for k, v in obj.items():
            if isinstance(v, str) and v.startswith('http'):
                return v
            res = extract_first_url_value(v)
            if res:
                return res
    return None


def main():
    if not os.path.exists(MAPPING):
        print('mapping_preview.json not found; run migration dry-run first')
        return 1
    with open(MAPPING, 'r', encoding='utf-8') as f:
        data = json.load(f)

    changed = []
    for m in data.get('mappings', []):
        new_name = m['new_name']
        # extract short token between first dash and .json
        mobj = re.match(r'\d{2}-(.+)\.json$', new_name)
        short = mobj.group(1) if mobj else ''
        # consider bad tokens: numeric-only, True/False, single small tokens
        if re.fullmatch(r'[0-9]+', short) or short.lower() in ('true','false','1','2','3'):
            # try to read original file and find a URL
            old_path = m['old_path']
            token = None
            try:
                with open(old_path, 'r', encoding='utf-8') as fh:
                    obj = json.load(fh)
                url = extract_first_url_value(obj)
                if url:
                    parsed = urlparse(url)
                    path_parts = [p for p in parsed.path.split('/') if p]
                    if path_parts:
                        token = sanitize_token(path_parts[-1])
                    else:
                        # try query params (e.g., keywords)
                        try:
                            qs = parse_qs(parsed.query)
                            for qk in ('keywords', 'queries', 'query', 'q', 'search'):
                                if qk in qs and qs[qk]:
                                    token = sanitize_token(qs[qk][0])
                                    break
                        except Exception:
                            token = None
                        if not token:
                            host = parsed.netloc.split(':')[0]
                            token = sanitize_token(host.split('.')[-2] if '.' in host else host)
            except Exception:
                token = None
            if not token:
                # fallback to slug segment (take last part after '__' or last two words)
                slug = m.get('slug','')
                seg = slug.split('__')[-1] if '__' in slug else slug
                token = sanitize_token(seg)
            # ensure token isn't still numeric
            if re.fullmatch(r'[0-9]+', token):
                token = 'example'
            new_name_fixed = re.sub(r'^(\d{2})-.+', lambda mo: f"{mo.group(1)}-{token}.json", new_name)
            changed.append((m['slug'], m['old_name'], new_name, new_name_fixed))
            m['new_name'] = new_name_fixed
            m['new_path'] = os.path.join(os.path.dirname(m['old_path']), new_name_fixed)

    if changed:
        with open(MAPPING, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        print('Updated mapping_preview.json — fixed numeric tokens for these entries:')
        for c in changed:
            print(f"{c[0]}: {c[1]} -> {c[2]}  ->  {c[3]}")
    else:
        print('No numeric tokens found to fix.')
    return 0

if __name__ == '__main__':
    raise SystemExit(main())
