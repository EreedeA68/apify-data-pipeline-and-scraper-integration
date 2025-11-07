#!/usr/bin/env python3
"""Simple dry-run utility: load a job from jobs.json, load its params_file, and print a summary.
This intentionally does NOT contact Apify.
"""
import json
import argparse
from pathlib import Path

parser = argparse.ArgumentParser(description='Dry-run a job locally: validate inputs and show a preview.')
parser.add_argument('--job', help='Job name from jobs.json', default='input_01_instagram_hashtag')
parser.add_argument('--jobs-file', help='Path to jobs.json', default='jobs.json')
args = parser.parse_args()

jobs_file = Path(args.jobs_file)
if not jobs_file.exists():
    print(f"Error: jobs file not found: {jobs_file}")
    raise SystemExit(2)

jobs = json.loads(jobs_file.read_text(encoding='utf-8'))
job = jobs.get(args.job)
if not job:
    print(f"Error: job '{args.job}' not found in {jobs_file}")
    raise SystemExit(2)

actor_id = job.get('actor_id')
params_file = job.get('params_file')
print(f"Job: {args.job}")
print(f"Actor ID: {actor_id}")
print(f"Params file: {params_file}")

p = Path(params_file)
if not p.exists():
    print(f"Error: params file does not exist: {p}")
    raise SystemExit(2)

try:
    data = json.loads(p.read_text(encoding='utf-8'))
except Exception as e:
    print(f"Error loading JSON from {p}: {e}")
    raise SystemExit(2)

print(f"Loaded input JSON with {len(data) if isinstance(data, dict) else 'N/A'} top-level keys/items.")
# print a compact preview
import pprint
pp = pprint.pformat(data, width=120)
print('\n--- Input preview (trimmed) ---')
print(pp)
print('--- End preview ---')

print('\nDry-run successful: inputs read and validated locally. No external calls were made.')
