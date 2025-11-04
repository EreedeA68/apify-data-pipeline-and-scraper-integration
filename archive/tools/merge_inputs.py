"""
Merge individual JSON input files from `tests/inputs/` into a single bundle file
`tests/inputs_bundle.json`. This helps reduce filesystem clutter while keeping
named, version-controlled example payloads.

Usage:
  python tools/merge_inputs.py --out tests/inputs_bundle.json --inputs tests/inputs

The script will not delete originals. It can optionally back them up.
"""
import os
import json
import argparse
from glob import glob


def normalize_key(filename: str) -> str:
    # derive a safe key from the filename (without extension)
    return os.path.splitext(os.path.basename(filename))[0]


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--inputs', default='tests/inputs', help='Directory containing input json files')
    p.add_argument('--out', default='tests/inputs_bundle.json', help='Output bundle path')
    p.add_argument('--backup', action='store_true', help='Copy originals to backups/inputs_TIMESTAMP (no delete)')
    args = p.parse_args()

    files = sorted(glob(os.path.join(args.inputs, '*.json')))
    if not files:
        print('No JSON input files found in', args.inputs)
        return

    bundle = {}
    for f in files:
        key = normalize_key(f)
        try:
            with open(f, 'r', encoding='utf-8') as fh:
                bundle[key] = json.load(fh)
        except Exception as e:
            print(f'Warning: could not load {f}: {e}')

    os.makedirs(os.path.dirname(args.out) or '.', exist_ok=True)
    with open(args.out, 'w', encoding='utf-8') as out:
        json.dump(bundle, out, indent=2, ensure_ascii=False)

    print('Wrote bundle:', args.out)


if __name__ == '__main__':
    main()
