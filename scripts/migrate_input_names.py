"""
Migration helper for renaming example input files to descriptive filenames.

Usage:
  python scripts/migrate_input_names.py --dry-run
  python scripts/migrate_input_names.py --apply  # performs git mv (recommended after review)

Behavior:
- Reads `docs/actors_catalog.json` for canonical example metadata.
- Scans `inputs/<actor_slug>/` for files containing the substring `example`.
- Builds descriptive short tokens from example metadata (or from file contents if needed).
- Produces a preview mapping and saves `scripts/mapping_preview.json`.
- With `--apply` executes `git mv` for each mapping (git required).

This script is conservative: it will only operate on files inside `inputs/`.
"""

import argparse
import json
import os
import re
import subprocess
import sys
from collections import defaultdict
from urllib.parse import urlparse, parse_qs

ROOT = os.path.dirname(os.path.dirname(__file__))  # Apify_Handler/
DOCS_CATALOG = os.path.join(ROOT, 'docs', 'actors_catalog.json')
INPUTS_DIR = os.path.join(ROOT, 'inputs')
OUT_PREVIEW = os.path.join(ROOT, 'scripts', 'mapping_preview.json')

PRIORITY_KEYS = [
    'startUrls', 'directUrls', 'queries', 'queries', 'keywords', 'hashtags', 'urls', 'query', 'keyword',
    'postIds', 'usernames', 'title', 'position', 'business_type', 'country', 'location', 'search'
]

CLEAN_RE = re.compile(r'[^a-z0-9\-]')
MULTI_HYPHEN = re.compile(r'-+')


def sanitize_token(s: str, maxlen=40):
    s = s.lower()
    s = re.sub(r"https?://", '', s)
    s = s.replace('_', ' ')
    s = re.sub(r'[^a-z0-9\s\-]', ' ', s)
    s = re.sub(r'\s+', '-', s.strip())
    s = MULTI_HYPHEN.sub('-', s)
    if len(s) > maxlen:
        return s[:maxlen].rstrip('-')
    return s or 'example'


def short_from_value(v):
    if not v:
        return None
    if isinstance(v, list):
        # try to find a URL first
        for item in v:
            # handle dict entries that commonly contain URLs
            if isinstance(item, dict):
                for candidate_key in ('url', 'startUrl', 'directUrl', 'link'):
                    if candidate_key in item and isinstance(item[candidate_key], str):
                        item = item[candidate_key]
                        break
            if isinstance(item, str) and (item.startswith('http') or '/' in item):
                try:
                    parsed = urlparse(item)
                    # prefer a meaningful path segment (e.g., /natgeo/ -> natgeo)
                    path_parts = [p for p in parsed.path.split('/') if p]
                    GENERIC_PATHS = {'search', 'jobs', 'job', 'index'}
                    if path_parts:
                        last = path_parts[-1]
                        # if the last path segment is generic (e.g., 'search'), prefer query params
                        if last in GENERIC_PATHS:
                            try:
                                qs = parse_qs(parsed.query)
                                for qk in ('keywords', 'queries', 'query', 'q', 'search'):
                                    if qk in qs and qs[qk]:
                                        return sanitize_token(qs[qk][0])
                            except Exception:
                                pass
                        # otherwise use the last meaningful path segment
                        token = last
                        return sanitize_token(token)
                    host = parsed.netloc or item
                    host = host.split(':')[0]
                    token = host.split('.')[-2] if '.' in host else host
                    return sanitize_token(token)
                except Exception:
                    continue
        # fallback to joining short list
        for item in v:
            if isinstance(item, str) and item.strip():
                return sanitize_token(item)
        return None
    if isinstance(v, str):
        s = v.strip()
        if s.startswith('http'):
            try:
                parsed = urlparse(s)
                path_parts = [p for p in parsed.path.split('/') if p]
                GENERIC_PATHS = {'search', 'jobs', 'job', 'index'}
                if path_parts:
                    last = path_parts[-1]
                    if last in GENERIC_PATHS:
                        try:
                            qs = parse_qs(parsed.query)
                            for qk in ('keywords', 'queries', 'query', 'q', 'search'):
                                if qk in qs and qs[qk]:
                                    return sanitize_token(qs[qk][0])
                        except Exception:
                            pass
                    token = last
                    return sanitize_token(token)
                # look for query params with keywords (fallback)
                try:
                    qs = parse_qs(parsed.query)
                    for qk in ('keywords', 'queries', 'query', 'q', 'search'):
                        if qk in qs and qs[qk]:
                            return sanitize_token(qs[qk][0])
                except Exception:
                    pass
                host = parsed.netloc or s
                host = host.split(':')[0]
                token = host.split('.')[-2] if '.' in host else host
                return sanitize_token(token)
            except Exception:
                pass
        # if long text with commas, pick first chunk
        s2 = s.split(',')[0]
        # take up to first 3 words
        tokens = s2.split()
        token = ' '.join(tokens[:3])
        return sanitize_token(token)
    return None


def build_short_desc(example_meta):
    # look through priority keys
    for k in PRIORITY_KEYS:
        if k in example_meta:
            token = short_from_value(example_meta[k])
            if token:
                # if token is purely numeric or too-generic, try other fields
                if re.fullmatch(r"\d+", token) or token in ("example", "facebook", "instagram", "linkedin", "indeed"):
                    # try other keys for a better token
                    for kk, vv in example_meta.items():
                        if kk == k:
                            continue
                        t2 = short_from_value(vv)
                        if t2 and not re.fullmatch(r"\d+", t2):
                            return t2
                    # fallback to using a slug-like token from any string field
                    for kk, vv in example_meta.items():
                        if isinstance(vv, str) and vv.strip():
                            return sanitize_token(vv)
                    return token
    # fallback: use first scalar field
    for k, v in example_meta.items():
        if isinstance(v, str) and v.strip():
            return sanitize_token(v)
        if isinstance(v, (int, float)):
            return str(v)
    return 'example'


def load_catalog():
    if not os.path.exists(DOCS_CATALOG):
        print(f"Warning: docs catalog not found at {DOCS_CATALOG}")
        return {}
    with open(DOCS_CATALOG, 'r', encoding='utf-8') as f:
        data = json.load(f)
    mapping = {item['slug']: item.get('examples', []) for item in data}
    return mapping


def find_input_files():
    result = []
    if not os.path.isdir(INPUTS_DIR):
        print(f"Inputs directory not found at {INPUTS_DIR}")
        return result
    for slug in os.listdir(INPUTS_DIR):
        actor_folder = os.path.join(INPUTS_DIR, slug)
        if not os.path.isdir(actor_folder):
            continue
        files = [f for f in os.listdir(actor_folder) if os.path.isfile(os.path.join(actor_folder, f))]
        # pick files that contain 'example' in name (legacy pattern)
        example_files = [f for f in files if 'example' in f.lower() or re.match(r'example-?\d+', f.lower())]
        example_files.sort()
        if example_files:
            result.append((slug, actor_folder, example_files))
    return result


def propose_mapping(catalog):
    found = find_input_files()
    all_mappings = []
    duplicates = defaultdict(int)

    for slug, folder, files in found:
        examples_meta = catalog.get(slug, [])
        for idx, fname in enumerate(files):
            abs_old = os.path.join(folder, fname)
            # prefer metadata example if available
            meta = None
            if idx < len(examples_meta):
                meta = examples_meta[idx]
            else:
                # try reading file itself
                try:
                    with open(abs_old, 'r', encoding='utf-8') as fh:
                        meta = json.load(fh)
                except Exception:
                    meta = {}
            short = build_short_desc(meta or {})
            index_label = idx + 1
            base = f"{index_label:02d}-{short}.json"
            # ensure uniqueness among this folder
            key = (slug, base)
            if duplicates[key] > 0:
                base = f"{index_label:02d}-{short}-{duplicates[(slug, (short))]+1}.json"
            duplicates[(slug, short)] += 1
            new_abs = os.path.join(folder, base)
            all_mappings.append({
                'slug': slug,
                'old_name': fname,
                'old_path': abs_old,
                'new_name': base,
                'new_path': new_abs
            })
    return all_mappings


def save_preview(mappings):
    out = {'mappings': mappings}
    with open(OUT_PREVIEW, 'w', encoding='utf-8') as f:
        json.dump(out, f, indent=2, ensure_ascii=False)
    print(f"Wrote preview mapping to {OUT_PREVIEW}")


def apply_moves(mappings):
    errors = []
    for m in mappings:
        old = m['old_path']
        new = m['new_path']
        # if new exists, skip and warn
        if os.path.exists(new):
            errors.append((old, new, 'target exists'))
            print(f"Skipping {old} -> {new}: target exists")
            continue
        # ensure parent dir exists
        os.makedirs(os.path.dirname(new), exist_ok=True)
        # run git mv
        try:
            subprocess.run(['git', 'mv', old, new], check=True)
            print(f"git mv '{old}' -> '{new}'")
        except subprocess.CalledProcessError as e:
            # fallback to os.rename if git mv fails
            try:
                os.rename(old, new)
                print(f"os.rename '{old}' -> '{new}'")
            except Exception as ex:
                errors.append((old, new, str(ex)))
                print(f"Failed to move {old} -> {new}: {ex}")
    return errors


def print_commands(mappings):
    print('\nPreview git mv commands:')
    for m in mappings:
        print(f"git mv '{m['old_path']}' '{m['new_path']}'")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--dry-run', action='store_true', help='Produce preview mapping only')
    parser.add_argument('--apply', action='store_true', help='Perform git mv operations')
    args = parser.parse_args()

    catalog = load_catalog()
    mappings = propose_mapping(catalog)
    if not mappings:
        print('No example files found for migration.')
        return 0

    # show a compact preview
    for m in mappings:
        print(f"{m['slug']}: {m['old_name']} -> {m['new_name']}")

    save_preview(mappings)
    print_commands(mappings)

    if args.apply:
        confirm = input('\nApply these moves? Type YES to proceed: ')
        if confirm.strip() == 'YES':
            errors = apply_moves(mappings)
            if errors:
                print('\nCompleted with errors:')
                for e in errors:
                    print(e)
                return 2
            else:
                print('\nAll moves applied successfully.')
                return 0
        else:
            print('Aborted by user.')
            return 1
    else:
        print('\nDry-run complete. If the preview looks good, re-run with --apply to perform the renames.')
        return 0


if __name__ == '__main__':
    sys.exit(main())
