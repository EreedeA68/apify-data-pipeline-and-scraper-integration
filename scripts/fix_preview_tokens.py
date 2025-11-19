import json
import os
import re
import urllib.parse

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
PREVIEW = os.path.join(ROOT, 'scripts', 'mapping_preview.json')
CATALOG = os.path.join(ROOT, 'docs', 'actors_catalog.json')


def slugify(s: str) -> str:
    s = s.lower()
    s = re.sub(r"[^a-z0-9]+", '-', s)
    s = re.sub(r'-{2,}', '-', s)
    s = s.strip('-')
    if not s:
        return 'example'
    return s[:60]


def token_from_url(u: str):
    try:
        p = urllib.parse.urlparse(u)
        path = p.path.rstrip('/')
        if path:
            last = os.path.basename(path)
            if last and not re.fullmatch(r'\d+|index', last):
                return slugify(last)
        # try query params
        q = urllib.parse.parse_qs(p.query)
        for key in ('keywords', 'keyword', 'q', 'query', 'search'):
            if key in q and q[key]:
                return slugify(q[key][0])
        # fallback to hostname
        host = p.netloc.split('.')
        if host:
            return slugify(host[0])
    except Exception:
        pass
    return None


def extract_token_from_example(obj):
    # priority list of fields
    if not isinstance(obj, dict):
        return None
    for key in ('startUrls', 'directUrls', 'urls', 'url', 'startUrls', 'directUrl'):
        v = obj.get(key)
        if isinstance(v, list) and v:
            for u in v:
                t = token_from_url(u)
                if t:
                    return t
        if isinstance(v, str):
            t = token_from_url(v)
            if t:
                return t

    # query-like fields
    for key in ('keywords', 'keyword', 'queries', 'query', 'q', 'search'):
        v = obj.get(key)
        if isinstance(v, list) and v:
            return slugify('-'.join(map(str, v)))
        if isinstance(v, str) and v:
            return slugify(v)

    # usernames / handles
    for key in ('username', 'usernames', 'user', 'users', 'account'):
        v = obj.get(key)
        if isinstance(v, list) and v:
            return slugify(str(v[0]))
        if isinstance(v, str) and v:
            return slugify(v)

    # hashtags
    for key in ('hashtags', 'tag', 'tags'):
        v = obj.get(key)
        if isinstance(v, list) and v:
            return slugify('-'.join(v))

    # title / search
    for key in ('title', 'search', 'q'):
        v = obj.get(key)
        if isinstance(v, str) and v:
            return slugify(v)

    return None


def main():
    preview = json.load(open(PREVIEW, encoding='utf-8'))
    catalog = {}
    if os.path.exists(CATALOG):
        try:
            cdata = json.load(open(CATALOG, encoding='utf-8'))
            for a in cdata.get('actors', []):
                slug = a.get('slug')
                examples = a.get('examples') or []
                catalog[slug] = examples
        except Exception:
            pass

    mappings = preview.get('mappings', [])
    by_slug = {}
    for m in mappings:
        by_slug.setdefault(m['slug'], []).append(m)

    changed = 0
    for slug, items in by_slug.items():
        used = set()
        # collect existing new basenames for uniqueness
        for it in items:
            used.add(os.path.basename(it['new_path']).lower())

        # load canonical examples list
        examples = catalog.get(slug, [])

        for i, it in enumerate(items, start=1):
            new_basename = os.path.basename(it['new_path'])
            token = new_basename.rsplit('.', 1)[0]
            # detect numeric-only or boolean-like tokens or short numeric tokens
            if re.fullmatch(r'\d+(-\d+)?', token) or token.lower() in ('true', 'false') or re.fullmatch(r'0?\d+$', token):
                # try catalog example at same index-1
                cand = None
                if i-1 < len(examples):
                    cand = extract_token_from_example(examples[i-1])
                # fallback to reading original input file
                if not cand:
                    try:
                        oldp = it.get('old_path')
                        if oldp and os.path.exists(oldp):
                            obj = json.load(open(oldp, encoding='utf-8'))
                            cand = extract_token_from_example(obj)
                    except Exception:
                        cand = None

                if not cand:
                    cand = 'example'

                base = f"{i:02d}-{cand}.json"
                # ensure uniqueness per slug
                cnt = 1
                uniq = base
                while uniq.lower() in used:
                    cnt += 1
                    uniq = f"{i:02d}-{cand}-{cnt}.json"

                # update mapping paths
                it['new_name'] = uniq
                it['new_path'] = os.path.join(os.path.dirname(it['old_path']), uniq)
                used.add(uniq.lower())
                changed += 1

    if changed:
        json.dump(preview, open(PREVIEW, 'w', encoding='utf-8'), indent=2, ensure_ascii=False)
        print(f'Updated {changed} mappings in {PREVIEW}')
    else:
        print('No changes needed')


if __name__ == '__main__':
    main()
