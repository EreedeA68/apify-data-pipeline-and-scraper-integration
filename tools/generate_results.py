"""
generate_results.py
-------------------
Generate deterministic fake result files for all inputs referenced in `tasks.json`.

This script intentionally does not call Apify. It produces JSON arrays of records
that resemble scraped output so you can validate the pipeline and comparison tools
without running live actors.

Usage (PowerShell):
    python tools\\generate_results.py --dir results --fake

Options:
  --dir   Directory to write results files (default: results)
  --fake  Generate fake outputs (default). If --live is implemented later, it would call Apify.
  --all   Process all tasks found in `tasks.json` (default behavior).
"""
from __future__ import annotations
import json
import os
import argparse
import datetime
from pathlib import Path


def load_json(path: Path):
    try:
        with path.open('r', encoding='utf-8') as f:
            return json.load(f)
    except Exception:
        return None


def make_fake_items(actor_id: str, run_input: dict, count: int = 3):
    """Create a small deterministic list of fake records derived from the input."""
    safe_actor = actor_id.replace('/', '_') if actor_id else 'unknown_actor'
    # use some stable data from run_input to populate items
    preview = {}
    if isinstance(run_input, dict):
        # pick up to 3 keys to show in preview
        for i, k in enumerate(sorted(run_input.keys())[:3]):
            # stringify complex values
            v = run_input.get(k)
            preview[k] = v if isinstance(v, (str, int, float, bool, type(None))) else str(v)
    else:
        preview['input'] = str(run_input)

    items = []
    for i in range(1, count + 1):
        item = {
            'id': f"{safe_actor}_{i}",
            'source_actor': actor_id,
            'generated_at': datetime.datetime.utcnow().isoformat() + 'Z',
            'index': i,
            'preview': preview,
        }
        items.append(item)
    return items


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--dir', default='results', help='Directory to save generated results')
    parser.add_argument('--fake', action='store_true', default=True, help='Generate fake results (default)')
    parser.add_argument('--tasks', default='tasks.json', help='Path to tasks.json')
    args = parser.parse_args()

    tasks_path = Path(args.tasks)
    tasks = load_json(tasks_path)
    if tasks is None:
        print(f"❌ Could not read tasks file at {tasks_path}")
        return 1

    # tasks.json in this repo uses a top-level `tasks` array
    tasks_list = tasks.get('tasks') if isinstance(tasks, dict) and 'tasks' in tasks else tasks
    if not tasks_list:
        print("❌ No tasks found in tasks.json")
        return 1

    out_dir = Path(args.dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    generated = []
    for t in tasks_list:
    # each task entry may have 'actor_id' and 'params_file'
        actor_id = t.get('actor_id') if isinstance(t, dict) else None
        params_file = t.get('params_file') if isinstance(t, dict) else None
        if not params_file:
            # skip tasks that don't reference an input file
            continue

        params_path = Path(params_file)
        run_input = load_json(params_path)
        if run_input is None:
            print(f"⚠️  Skipping {params_file} — could not load or empty")
            continue

    # generate fake items
        items = make_fake_items(actor_id or params_path.stem, run_input, count=3)

        timestamp = datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
        safe_name = (actor_id or params_path.stem).replace('/', '_')
        out_file = out_dir / f"{safe_name}_{timestamp}.json"
        with out_file.open('w', encoding='utf-8') as f:
            json.dump(items, f, indent=2)

        generated.append(str(out_file))
        print(f"Generated: {out_file} ({len(items)} items)")

    print(f"\nDone. {len(generated)} result files written to {out_dir}")
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
