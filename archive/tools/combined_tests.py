#!/usr/bin/env python3
"""Tool to create a single combined test module and run tests selectively.

Usage examples:
  # create combined bundle file that imports all test modules
  python tools/combined_tests.py --bundle

  # run the combined bundle with pytest
  python tools/combined_tests.py --run-bundle

  # run a single test file by name (path relative to repo)
  python tools/combined_tests.py --run tests/test_large_dataset_streaming.py

  # list discovered test files
  python tools/combined_tests.py --list

This is safer than concatenating files — the bundle simply does "from tests.test_x import *"
so pytest discovers the test functions in one module file.
"""
from __future__ import annotations

import argparse
import glob
import os
import sys
from pathlib import Path
from typing import List


def discover_tests(tests_dir: Path) -> List[Path]:
    pattern = str(tests_dir / "test_*.py")
    files = [Path(p) for p in glob.glob(pattern)]
    files.sort()
    return files


def make_module_name(test_path: Path) -> str:
    # assume tests are under the `tests/` package
    name = test_path.stem  # test_xxx
    return f"tests.{name}"


def create_bundle(bundle_path: Path, test_files: List[Path]) -> None:
    bundle_path.parent.mkdir(parents=True, exist_ok=True)
    with bundle_path.open("w", encoding="utf8") as fh:
        fh.write("""# Auto-generated combined test bundle.
# This file imports all test modules so pytest can run them from a single file.
""")
        fh.write("\n")
        for p in test_files:
            module = make_module_name(p)
            fh.write(f"from {module} import *\n")
    print(f"Wrote combined bundle: {bundle_path}")


def run_pytest(targets: List[str], extra_args: List[str]) -> int:
    # Import pytest lazily to avoid requiring it when only listing
    try:
        import pytest
    except Exception as e:
        print("pytest is required to run tests. Install it in your environment.")
        raise

    args = targets + extra_args
    print("Running pytest with args:", args)
    return pytest.main(args)


def _prepare_inputs_from_bundle(repo_root: Path) -> List[Path]:
    """Ensure tests/inputs contains per-file JSONs by writing entries from the
    inputs bundle (`tests/inputs/inputs_bundle.json`) if they are missing.

    Returns a list of files that were created by this helper (so they can be
    cleaned up afterwards).
    """
    created: List[Path] = []
    bundle_paths = [repo_root / 'tests' / 'inputs' / 'inputs_bundle.json', repo_root / 'tests' / 'inputs_bundle.json']
    bundle = None
    for p in bundle_paths:
        if p.exists():
            try:
                import json as _json
                bundle = _json.loads(p.read_text(encoding='utf8'))
            except Exception:
                bundle = None
            break

    if not bundle:
        return created

    inputs_dir = repo_root / 'tests' / 'inputs'
    inputs_dir.mkdir(parents=True, exist_ok=True)

    for key, payload in bundle.items():
        filename = inputs_dir / f"{key}.json"
        if not filename.exists():
            try:
                import json as _json
                filename.write_text(_json.dumps(payload, indent=2), encoding='utf8')
                created.append(filename)
            except Exception:
                continue

    return created


def _cleanup_created_inputs(created: List[Path]):
    for p in created:
        try:
            if p.exists():
                p.unlink()
        except Exception:
            pass


def main(argv: List[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="cmd")

    sub.add_parser("list", help="List discovered test files")
    sub.add_parser("bundle", help="Create combined bundle file")
    p_bundle = sub.add_parser("run-bundle", help="Run the created bundle with pytest")
    p_bundle.add_argument("--bundle-path", default="tests/combined_tests_bundle.py", help="Where to write the bundle")

    p_run = sub.add_parser("run", help="Run a specific test file (path) or module name")
    p_run.add_argument("target", help="path or test name")

    sub.add_parser("all", help="Run all discovered test files")

    p_listparts = sub.add_parser("list-parts", help="List named parts inside a combined file (BEGIN/END markers)")
    p_listparts.add_argument("--combined", default="tests/combined_all_tests.py", help="Combined file to parse")

    p_runpart = sub.add_parser("run-part", help="Run a named part from a combined file")
    p_runpart.add_argument("part", help="Part name (e.g. test_pagination)")
    p_runpart.add_argument("--combined", default="tests/combined_all_tests.py", help="Combined file to parse")

    parser.add_argument("--pytest-arg", action="append", default=[], help="Extra pytest args (can be repeated)")
    args = parser.parse_args(argv)

    repo_root = Path(__file__).resolve().parent.parent
    tests_dir = repo_root / "tests"
    if not tests_dir.exists():
        print(f"Tests directory not found: {tests_dir}")
        return 2

    test_files = discover_tests(tests_dir)

    # handle subcommands
    if args.cmd == "list":
        for p in test_files:
            print(p.name)
        return 0

    if args.cmd == "bundle":
        bundle_path = Path("tests/combined_tests_bundle.py")
        create_bundle(bundle_path, test_files)
        return 0

    if args.cmd == "run-bundle":
        bundle_path = Path(args.bundle_path)
        if not bundle_path.exists():
            print("Bundle does not exist; creating it first.")
            create_bundle(bundle_path, test_files)
        # prepare inputs from bundle so tests that expect files under tests/inputs/ pass
        created = _prepare_inputs_from_bundle(repo_root)
        try:
            return run_pytest([str(bundle_path)], args.pytest_arg)
        finally:
            _cleanup_created_inputs(created)

    if args.cmd == "run":
        target = args.target
        candidate = Path(target)
        if candidate.is_file():
            targets = [str(candidate)]
        else:
            matches = [str(p) for p in test_files if p.name == target or p.stem == target or p.stem.endswith(target)]
            if not matches:
                print(f"No test file matched '{target}'. Use 'list' to see available tests.")
                return 3
            targets = matches
        created = _prepare_inputs_from_bundle(repo_root)
        try:
            return run_pytest(targets, args.pytest_arg)
        finally:
            _cleanup_created_inputs(created)

    if args.cmd == "all":
        targets = [str(p) for p in test_files]
        created = _prepare_inputs_from_bundle(repo_root)
        try:
            return run_pytest(targets, args.pytest_arg)
        finally:
            _cleanup_created_inputs(created)

    if args.cmd == "list-parts":
        combined = Path(args.combined)
        parts = parse_combined_parts(combined)
        for k, info in parts.items():
            print(k)
        return 0

    if args.cmd == "run-part":
        combined = Path(args.combined)
        parts = parse_combined_parts(combined)
        if args.part not in parts:
            print(f"Part '{args.part}' not found in {combined}. Available: {', '.join(parts.keys())}")
            return 4
        part_text = parts[args.part]
        # write the extracted part into a temporary file under tests/ so pytest
        # collects fixtures from tests/conftest.py.
        tmp_dir = repo_root / 'tests' / '.tmp_tests'
        tmp_dir.mkdir(parents=True, exist_ok=True)
        temp_path = str(tmp_dir / f"part_{args.part}.py")
        # Prepend a small bootstrapping block so the extracted part can import
        # project modules (e.g., `apify_wrapper`) when run from the temp dir.
        bootstrap = (
            "import sys, os\n"
            "ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))\n"
            "if ROOT not in sys.path:\n"
            "    sys.path.insert(0, ROOT)\n\n"
        )
        with open(temp_path, 'w', encoding='utf8') as tf:
            tf.write(bootstrap + part_text)
        created = _prepare_inputs_from_bundle(repo_root)
        try:
            try:
                return run_pytest([temp_path], args.pytest_arg)
            finally:
                try:
                    os.remove(temp_path)
                except Exception:
                    pass
        finally:
            _cleanup_created_inputs(created)

    parser.print_help()
    return 1


def parse_combined_parts(combined_path: Path) -> dict:
    """Parse a combined test file and return a mapping of part_name -> source text.

    It looks for separators in the form:
      # ------------------ BEGIN FILE: test_xyz.py ------------------
    and the corresponding END line. The part name will be derived from the filename
    (without extension), e.g. 'test_xyz'.
    """
    parts: dict[str, str] = {}
    if not combined_path.exists():
        return parts
    text = combined_path.read_text(encoding="utf8")
    lines = text.splitlines()
    start_idx = None
    current_name = None
    buffer: List[str] = []
    for ln in lines:
        if ln.startswith("# ------------------ BEGIN FILE:"):
            # begin new part
            # parse filename
            try:
                marker = ln.split("BEGIN FILE:", 1)[1].strip()
                fname = marker.split()[0]
                if fname.endswith('.py'):
                    part_name = Path(fname).stem
                else:
                    part_name = fname
            except Exception:
                part_name = f"part_{len(parts)+1}"
            start_idx = True
            current_name = part_name
            buffer = []
            continue
        if ln.startswith("# ------------------ END FILE:") and current_name:
            parts[current_name] = "\n".join(buffer)
            current_name = None
            start_idx = None
            buffer = []
            continue
        if current_name:
            buffer.append(ln)
    return parts


if __name__ == "__main__":
    raise SystemExit(main())
