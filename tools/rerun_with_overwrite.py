#!/usr/bin/env python3
"""Rerun failed entries using run.py with --overwrite.

Reads `rerun_auto_summary.json` (or a provided file), finds entries where the previous
run had a non-zero return code or produced no result files, and invokes:

  python run.py run --job <job> --example <n> --overwrite

Captures stdout/stderr to logs/reruns-overwrite/<actor>/example-<n>_<ts>.log and
writes a machine-readable summary to `rerun_overwrite_summary.json`.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List


def now_ts() -> str:
    return datetime.utcnow().strftime("%Y%m%dT%H%M%SZ")


def load_json(p: Path) -> Any:
    with p.open('r', encoding='utf-8-sig') as f:
        return json.load(f)


def save_json(obj: Any, p: Path) -> None:
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open('w', encoding='utf-8') as f:
        json.dump(obj, f, indent=2, ensure_ascii=False)


def run_entry(python_exe: str, job: str, example: str, actor: str, log_path: Path, cwd: Path) -> Dict:
    cmd = [python_exe, 'run.py', 'run', '--job', job, '--example', str(example), '--overwrite']
    env = os.environ.copy()
    env.setdefault('PYTHONIOENCODING', 'utf-8')
    env.setdefault('PYTHONUTF8', '1')
    start = datetime.utcnow().isoformat() + 'Z'
    proc = subprocess.run(cmd, cwd=str(cwd), capture_output=True, text=True, encoding='utf-8', errors='replace', env=env)
    end = datetime.utcnow().isoformat() + 'Z'
    log_path.parent.mkdir(parents=True, exist_ok=True)
    with log_path.open('w', encoding='utf-8') as f:
        f.write(f"# Command: {' '.join(cmd)}\n")
        f.write(f"# Start: {start}\n")
        f.write(f"# End:   {end}\n\n")
        f.write('--- STDOUT ---\n')
        f.write(proc.stdout or '')
        f.write('\n--- STDERR ---\n')
        f.write(proc.stderr or '')
    return {'returncode': proc.returncode, 'stdout': proc.stdout, 'stderr': proc.stderr, 'start': start, 'end': end, 'log': str(log_path)}


def main(argv: List[str] | None = None) -> int:
    argv = argv if argv is not None else sys.argv[1:]
    import argparse
    p = argparse.ArgumentParser()
    p.add_argument('--summary', default='rerun_auto_summary.json')
    p.add_argument('--out', default='rerun_overwrite_summary.json')
    p.add_argument('--python', default=sys.executable)
    p.add_argument('--cwd', default='.')
    args = p.parse_args(argv)

    summary_file = Path(args.summary)
    if not summary_file.exists():
        print('Summary file not found:', summary_file, file=sys.stderr)
        return 2

    data = load_json(summary_file)
    cwd = Path(args.cwd)
    python_exe = args.python
    out: List[Dict] = []
    ts = now_ts()

    for item in data:
        actor = item.get('actor')
        example = item.get('example')
        job = item.get('job')
        run_info = item.get('run') or {}
        rc = run_info.get('returncode', 1)
        produced = bool(item.get('result_files'))

        # rerun if prior run failed or produced no result files
        if rc != 0 or not produced:
            actor_slug = actor
            log_path = Path('logs') / 'reruns-overwrite' / actor_slug / f"example-{example}_{ts}.log"
            print(f"Re-running job: {job} example: {example} -> log: {log_path}")
            info = run_entry(python_exe, job, example, actor_slug, log_path, cwd)
            item_out = {'actor': actor, 'example': example, 'job': job, 'run': info}
            # find produced files
            resdir = Path('results') / actor_slug
            produced_files = []
            if resdir.exists():
                for pfile in sorted(resdir.glob(f"*example-{example}*.json"), key=lambda x: x.stat().st_mtime, reverse=True):
                    produced_files.append(str(pfile))
            item_out['result_files'] = produced_files
            out.append(item_out)

    save_json(out, Path(args.out))
    print('Wrote summary to', args.out)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
