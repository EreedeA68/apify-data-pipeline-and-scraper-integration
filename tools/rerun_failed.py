#!/usr/bin/env python3
"""
Rerun failed examples listed in `failing_examples.json`.

This script will:
- read the failing examples file (default: failing_examples.json)
- for each entry, back up any existing result JSONs and manifests for that actor/example
- invoke `python run.py run --job <job> --example <n>` and capture stdout/stderr to logs
- save a machine-readable summary to `rerun_auto_summary.json`

Usage:
    python tools/rerun_failed.py [--failing-file PATH] [--jobs-file PATH]

Notes:
- This script does not modify example input files. It assumes the inputs have been fixed.
- It creates backups under `results/backups_auto/<actor>/<timestamp>/` before running.
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List


def now_ts() -> str:
    return datetime.utcnow().strftime("%Y%m%dT%H%M%SZ")


def load_json(path: Path) -> Any:
    # Support files that may start with a UTF-8 BOM
    with path.open("r", encoding="utf-8-sig") as f:
        return json.load(f)


def save_json(obj: Any, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        json.dump(obj, f, indent=2, ensure_ascii=False)


def find_job_for_actor(jobs_file: Path, actor_slug: str) -> str | None:
    try:
        jobs = load_json(jobs_file)
    except Exception:
        return None
    # jobs is expected to be a mapping of job_name -> { actor_id: ... }
    for name, meta in jobs.items():
        actor_id = meta.get("actor_id") if isinstance(meta, dict) else None
        if not actor_id:
            continue
        slug = actor_id.replace("/", "__")
        if slug == actor_slug:
            return name
    return None


def backup_existing_results(results_dir: Path, actor: str, example: str, backup_root: Path) -> List[str]:
    saved: List[str] = []
    if not results_dir.exists():
        return saved
    pattern = f"*example-{example}*.json"
    backup_dir = backup_root / actor / now_ts()
    backup_dir.mkdir(parents=True, exist_ok=True)
    for p in results_dir.glob(pattern):
        dest = backup_dir / p.name
        shutil.move(str(p), str(dest))
        saved.append(str(dest))
    # backup manifests
    for m in results_dir.glob(f"manifest_{actor}*_*.json"):
        dest = backup_dir / m.name
        shutil.move(str(m), str(dest))
        saved.append(str(dest))
    return saved


def run_example(python_exe: str, job: str, example: str, log_path: Path, cwd: Path) -> Dict[str, Any]:
    cmd = [python_exe, "run.py", "run", "--job", job, "--example", str(example)]
    start = datetime.utcnow().isoformat() + "Z"
    # Ensure the child Python process uses UTF-8 for IO so characters like emojis
    # don't cause a 'charmap' encoding error on Windows console locales.
    env = os.environ.copy()
    env.setdefault("PYTHONIOENCODING", "utf-8")
    env.setdefault("PYTHONUTF8", "1")
    proc = subprocess.run(
        cmd,
        cwd=str(cwd),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        env=env,
    )
    end = datetime.utcnow().isoformat() + "Z"
    # write log
    log_path.parent.mkdir(parents=True, exist_ok=True)
    with log_path.open("w", encoding="utf-8") as f:
        f.write(f"# Command: {' '.join(cmd)}\n")
        f.write(f"# Start: {start}\n")
        f.write(f"# End:   {end}\n\n")
        f.write("--- STDOUT ---\n")
        f.write(proc.stdout or "")
        f.write("\n--- STDERR ---\n")
        f.write(proc.stderr or "")

    return {
        "returncode": proc.returncode,
        "stdout": proc.stdout,
        "stderr": proc.stderr,
        "start": start,
        "end": end,
    }


def main(argv: List[str] | None = None) -> int:
    argv = argv if argv is not None else sys.argv[1:]
    p = argparse.ArgumentParser()
    p.add_argument("--failing-file", default="failing_examples.json")
    p.add_argument("--jobs-file", default="jobs.json")
    p.add_argument("--results-dir", default="results")
    p.add_argument("--backup-root", default="results/backups_auto")
    p.add_argument("--log-dir", default="logs/reruns")
    p.add_argument("--python", default=sys.executable)
    p.add_argument("--cwd", default=".")
    p.add_argument("--out-summary", default="rerun_auto_summary.json")
    args = p.parse_args(argv)

    failing_file = Path(args.failing_file)
    jobs_file = Path(args.jobs_file)
    results_root = Path(args.results_dir)
    backup_root = Path(args.backup_root)
    log_root = Path(args.log_dir)
    python_exe = args.python
    cwd = Path(args.cwd)

    if not failing_file.exists():
        print(f"Failing file not found: {failing_file}")
        return 2

    try:
        fails = load_json(failing_file)
    except Exception as e:
        print("Failed to read failing file:", e)
        return 3

    summary: List[Dict[str, Any]] = []
    ts = now_ts()

    for item in fails:
        actor = str(item.get("actor"))
        example = str(item.get("example")) if item.get("example") is not None else ""
        job = item.get("job") or find_job_for_actor(jobs_file, actor)

        entry: Dict[str, Any] = {"actor": actor, "example": example, "job": job, "backups": [], "run": None, "result_files": []}

        if not job:
            entry["note"] = "no job mapping"
            print(f"Skipping {actor} example {example}: no job mapping")
            summary.append(entry)
            continue

        resdir = results_root / actor
        # backup existing results
        backed = backup_existing_results(resdir, actor, example, backup_root)
        entry["backups"] = backed

        # run
        log_path = log_root / actor / f"example-{example}_{ts}.log"
        print(f"Running job: {job} example: {example} -> log: {log_path}")
        run_info = run_example(python_exe, job, example, log_path, cwd)
        entry["run"] = {"log": str(log_path), **run_info}

        # detect produced result files
        produced = []
        if resdir.exists():
            for pfile in sorted(resdir.glob(f"*example-{example}*.json"), key=lambda x: x.stat().st_mtime, reverse=True):
                produced.append(str(pfile))
        entry["result_files"] = produced

        summary.append(entry)

    save_json(summary, Path(args.out_summary))
    print(f"Wrote summary to {args.out_summary}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
