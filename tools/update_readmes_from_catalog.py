#!/usr/bin/env python3
"""
Update per-actor README.md files' "## Examples" sections from
docs/actors_catalog.json. Supports a dry-run mode which prints unified
diffs without writing files.

Usage:
  python tools/update_readmes_from_catalog.py --dry-run
  python tools/update_readmes_from_catalog.py --apply

Safety: when --apply is provided, a backup `README.md.bak` is created
beside each modified README before writing.
"""
import json
import argparse
from pathlib import Path
import difflib

ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / 'docs' / 'actors_catalog.json'
ACTORS_DIR = ROOT / 'docs' / 'actors'


def format_examples(examples):
    parts = ['## Examples', '']
    if not examples:
        parts.append('_No curated examples available in the catalog._')
        parts.append('')
        return '\n'.join(parts)

    for i, ex in enumerate(examples, start=1):
        parts.append(f'### Example {i} — from catalog')
        parts.append('')
        # If example is a dict or list, pretty-print JSON-like with 2-space indent
        if isinstance(ex, (dict, list)):
            import json as _json
            block = _json.dumps(ex, indent=2, ensure_ascii=False)
            parts.append('```json')
            parts.append(block)
            parts.append('```')
        else:
            # raw string: include as-is in a fenced block
            parts.append('```json')
            parts.append(str(ex))
            parts.append('```')
        parts.append('')
    return '\n'.join(parts)


def replace_examples_section(readme_text, new_section):
    import re
    # find '## Examples' header and replace until next '^## ' or end
    m = re.search(r'(\n##\s+Examples\b)', readme_text, flags=re.IGNORECASE)
    if not m:
        # append at end
        if not readme_text.endswith('\n'):
            readme_text += '\n'
        return readme_text + '\n' + new_section + '\n'

    start = m.start(1)
    # find next '## ' after start
    m2 = re.search(r'\n##\s+', readme_text[start+1:], flags=re.IGNORECASE)
    if m2:
        end = start + 1 + m2.start()
    else:
        end = len(readme_text)
    new_text = readme_text[:start] + '\n' + new_section + '\n' + readme_text[end:]
    return new_text


def run(dry_run=True):
    if not CATALOG.exists():
        raise SystemExit(f'Catalog file not found: {CATALOG}')
    catalog = json.loads(CATALOG.read_text(encoding='utf-8'))
    summary = []
    for entry in catalog:
        slug = entry.get('slug')
        if not slug:
            continue
        readme_path = ACTORS_DIR / slug / 'README.md'
        if not readme_path.exists():
            summary.append((slug, 'MISSING_README'))
            continue
        old = readme_path.read_text(encoding='utf-8')
        new_section = format_examples(entry.get('examples', []))
        new = replace_examples_section(old, new_section)
        if old == new:
            summary.append((slug, 'UNCHANGED'))
            continue
        # produce unified diff
        diff = '\n'.join(difflib.unified_diff(
            old.splitlines(), new.splitlines(),
            fromfile=str(readme_path), tofile=str(readme_path) + ' (updated)', lineterm=''))
        summary.append((slug, 'CHANGED', diff))
        if not dry_run:
            # backup
            bak = readme_path.with_suffix('.md.bak')
            if not bak.exists():
                bak.write_text(old, encoding='utf-8')
            readme_path.write_text(new, encoding='utf-8')

    return summary


def main():
    p = argparse.ArgumentParser()
    g = p.add_mutually_exclusive_group()
    g.add_argument('--dry-run', action='store_true', help='Show diffs, do not write')
    g.add_argument('--apply', action='store_true', help='Write changes and create backups')
    args = p.parse_args()
    dry = not args.apply
    summary = run(dry_run=dry)
    # print concise summary
    for item in summary:
        if item[1] == 'MISSING_README':
            print(f'{item[0]}: MISSING README')
        elif item[1] == 'UNCHANGED':
            print(f'{item[0]}: unchanged')
        elif item[1] == 'CHANGED':
            slug = item[0]
            diff = item[2]
            print(f'{slug}: CHANGED — diff preview:')
            # print first 80 lines of diff for readability
            lines = diff.splitlines()
            for ln in lines[:80]:
                print('  ' + (ln[:200]))
            print('  ...')

    changed = [s for s in summary if len(s) > 1 and s[1] == 'CHANGED']
    print('\nSummary:')
    print(f'  total actors processed: {len(summary)}')
    print(f'  changed: {len(changed)}')
    if args.apply and changed:
        print('\nBackups created as README.md.bak beside each modified README.')


if __name__ == '__main__':
    main()
