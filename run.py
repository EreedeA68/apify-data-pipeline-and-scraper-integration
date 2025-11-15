# run.py
import os
import sys
import json
import argparse
import uuid
from pathlib import Path
from apify_wrapper import ApifyClientWrapper # Import the class
from typing import Union

# inputs & results root
REPO_ROOT = Path(__file__).resolve().parent
INPUTS_ROOT = REPO_ROOT / 'tests' / 'inputs'
RESULTS_ROOT = REPO_ROOT / 'results'
DOCS_DIR = REPO_ROOT / 'docs'
ACTORS_CATALOG = DOCS_DIR / 'actors_catalog.json'


def load_input_json(filepath: str) -> Union[dict, None]:
    """Safely loads a JSON file from a given path."""
    try:
        with open(filepath, 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        print(f"❌ Error: Input JSON file not found at '{filepath}'", file=sys.stderr)
        return None
    except json.JSONDecodeError:
        print(f"❌ Error: Invalid JSON in file '{filepath}'. Check syntax.", file=sys.stderr)
        return None
    except Exception as e:
        print(f"❌ Error loading JSON file: {e}", file=sys.stderr)
        return None

def main(argv=None):
    """Main function to parse arguments and call the wrapper.

    This function supports a small shorthand so the client can run:
      python run.py apify/facebookscraper example 1

    which is transformed into the equivalent: run --actor_id apify/facebookscraper --example 1
    """

    # prepare argv for parsing (support shorthand)
    raw = list(argv) if argv is not None else sys.argv[1:]
    known_cmds = {"run", "get-last-run", "listen", "create-webhook", "catalog", "actors", "examples"}
    # If the first token is not a known command and not an option, treat it as shorthand run
    if raw and raw[0] not in known_cmds and not raw[0].startswith('-'):
        translated = ['run', '--actor_id', raw[0]]
        if len(raw) > 1:
            if raw[1] in ('example', 'example-id') and len(raw) > 2:
                translated.extend(['--example', raw[2]])
            elif raw[1] in ('file', 'file-path') and len(raw) > 2:
                translated.extend(['--input_json', raw[2]])
        raw = translated

    # main parser
    parser = argparse.ArgumentParser(description="CLI Driver for the ApifyClientWrapper.")
    subparsers = parser.add_subparsers(dest="command", required=True, help="The command to execute.")

    # --- 'run' command ---
    # new behavior: run by job name using a mapping file (jobs.json by default).
    run_parser = subparsers.add_parser("run", help="Run a named job from a jobs file and get results.")
    run_parser.add_argument("--job", help="The job name as defined in the jobs file (e.g., 'input_01_instagram_hashtag').")
    # convenience positional actor id for simpler UX (backwards-compatible)
    run_parser.add_argument("--actor_id", help="(Backwards-compatible) The ID of the actor to run (e.g., 'username/actor-name').")
    run_parser.add_argument("--jobs-file", default='jobs.json', help="Path to the jobs mapping file (default: jobs.json)")
    # backwards-compatible direct mode (actor_id + input_json). if provided, these will be used
    # when --job is not supplied.
    run_parser.add_argument("--input_json", help="(Backwards-compatible) Path to the input JSON file for the actor run.")
    run_parser.add_argument("--format", choices=['json', 'csv'], default='json', help="Output format for results (default: json).")
    run_parser.add_argument("--dir", default='results', help="Directory to save results (default: results).")
    run_parser.add_argument('--example', type=int, default=None, help='Example index (1-based) to use from tests/inputs/<actor_slug>/example-<n>.json')
    run_parser.add_argument('--overwrite', action='store_true', help='If set, remove prior result/manifest files for this actor/example before saving the new result')
    run_parser.add_argument("--max-items", type=int, default=None, help="Limit number of items to fetch (passed to wrapper).")
    run_parser.add_argument('--list-examples', action='store_true', help='List available example files for the provided actor and exit')

    # --- 'get-last-run' command ---
    get_parser = subparsers.add_parser("get-last-run", help="Get results from the last run of an actor.")
    get_parser.add_argument("actor_id", help="The ID of the actor.")
    get_parser.add_argument("--status", default='SUCCEEDED', help="The status of the run to fetch (default: SUCCEEDED).")
    get_parser.add_argument("--format", choices=['json', 'csv'], default='json', help="Output format for results (default: json).")
    get_parser.add_argument("--dir", default='results', help="Directory to save results (default: results).")
    get_parser.add_argument("--max-items", type=int, default=None, help="Limit number of items to fetch when retrieving last run results.")
    
    # --- 'listen' command ---
    listen_parser = subparsers.add_parser("listen", help="Run an actor and listen to its events in real-time.")
    listen_parser.add_argument("actor_id", help="The ID of the actor to run.")
    listen_parser.add_argument("input_json", help="Path to the input JSON file for the actor run.")
    
    # --- 'create-webhook' command ---
    wh_parser = subparsers.add_parser("create-webhook", help="Create a webhook for an actor.")
    wh_parser.add_argument("actor_id", help="The ID of the actor.")
    wh_parser.add_argument("--url", required=True, help="The target URL for the webhook to send requests to.")
    wh_parser.add_argument("--events", nargs='+', required=True, 
                             help="List of event types (e.g., 'ACTOR.RUN.SUCCEEDED' 'ACTOR.RUN.FAILED').")

    # --- 'catalog' command ---
    # this replaces a simple --list flag. it lists job names from a jobs mapping file.
    catalog_parser = subparsers.add_parser("catalog", help="Show available jobs from a jobs file.")
    catalog_parser.add_argument("--jobs-file", default='jobs.json', help="Path to the jobs mapping file (default: jobs.json)")
    catalog_parser.add_argument("--show-actors", action='store_true', help="Also show actor ids alongside job names.")

    # --- 'actors' command ---
    actors_parser = subparsers.add_parser("actors", help="List known actors from docs/actors_catalog.json")
    actors_parser.add_argument("--source", default=str(ACTORS_CATALOG), help="Path to actors catalog (default: docs/actors_catalog.json)")

    # --- 'examples' command ---
    examples_parser = subparsers.add_parser("examples", help="List example files for a given actor slug (reads tests/inputs/<slug>/)")
    examples_parser.add_argument("actor_slug", help="Actor slug (e.g., apify__facebookscraper) or actor id (username/actor-name)")

    return parser.parse_args(raw)


if __name__ == "__main__":
    # Parse args first. Only require APIFY token for commands that actually call the API.
    args = main()
    result = None

    # Commands that require an authenticated Apify client
    needs_client = {"run", "get-last-run", "listen", "create-webhook"}
    client = None
    if args.command in needs_client:
        # 1. get api token (accept either APIFY_TOKEN or APIFY_API_TOKEN)
        api_token = os.getenv("APIFY_TOKEN") or os.getenv("APIFY_API_TOKEN")
        if not api_token:
            print("❌ Error: APIFY_TOKEN or APIFY_API_TOKEN environment variable is not set.", file=sys.stderr)
            print("Please set it before running the script:", file=sys.stderr)
            print("  (Linux/macOS) export APIFY_TOKEN='your_token_here'", file=sys.stderr)
            print("  (Windows)     set APIFY_TOKEN='your_token_here'", file=sys.stderr)
            sys.exit(1)
        else:
            used = 'APIFY_TOKEN' if os.getenv('APIFY_TOKEN') else 'APIFY_API_TOKEN'
            print(f"Using {used} for Apify authentication")

        # 2. initialize client
        try:
            client = ApifyClientWrapper(token=api_token)
        except ValueError as e:
            print(f"❌ Error initializing client: {e}", file=sys.stderr)
            sys.exit(1)

    # 4. execute the correct command
    try:
        if args.command == "run":
                # Load the jobs mapping and lookup the requested job
                try:
                    with open(args.jobs_file, 'r', encoding='utf-8') as jf:
                        jobs_map = json.load(jf)
                except FileNotFoundError:
                    print(f"❌ Error: Jobs file not found at '{args.jobs_file}'", file=sys.stderr)
                    sys.exit(1)
                except json.JSONDecodeError:
                    print(f"❌ Error: Could not decode JSON from '{args.jobs_file}'", file=sys.stderr)
                    sys.exit(1)

                # Determine mode: mapped job (preferred) or direct mode (backwards-compatible)
                if args.job:
                    job_name = args.job
                    job = jobs_map.get(job_name)
                    if not job:
                        print(f"❌ Error: Job '{job_name}' not found in '{args.jobs_file}'", file=sys.stderr)
                        sys.exit(1)

                    actor_id = job.get('actor_id')
                    params_file = job.get('params_file')
                    run_input = None
                    # Enforce per-job input files. Do not support bundle/params_key.
                    if not actor_id or not params_file:
                        print(f"❌ Error: Job '{job_name}' must contain 'actor_id' and 'params_file' fields.", file=sys.stderr)
                        sys.exit(1)

                    # If user specified an example index, prefer that example file under tests/inputs/<actor_slug>/
                    run_input = None
                    if args.example:
                        actor_slug = actor_id.replace('/', '__')
                        example_path = INPUTS_ROOT / actor_slug / f'example-{args.example}.json'
                        if not example_path.exists():
                            # try to auto-populate examples using tools.cli if available
                            try:
                                import tools.cli as tools_cli
                                ns = argparse.Namespace(use_archived=False, actor=actor_slug, count=6, force=False, dry_run=False)
                                tools_cli.cmd_populate_examples(ns)
                            except Exception:
                                pass
                        if example_path.exists():
                            run_input = load_input_json(str(example_path))
                            if run_input is None:
                                sys.exit(1)
                    if run_input is None:
                        run_input = load_input_json(params_file)
                        if run_input is None:
                            sys.exit(1)
                else:
                    # Backwards-compatible path: require both actor_id and input_json
                    if not args.actor_id or not args.input_json:
                        print("❌ Error: Either --job or both --actor_id and --input_json must be provided.", file=sys.stderr)
                        sys.exit(1)
                    actor_id = args.actor_id
                    run_input = load_input_json(args.input_json)
                    if run_input is None:
                        sys.exit(1)

                # Execute the run (live by default)
                result = client.run_actor_and_get_results(
                    actor_id=actor_id,
                    run_input=run_input,
                    output_format=args.format,
                    results_dir=args.dir,
                    max_items=args.max_items
                )
                # If user only wanted to list examples, show them and exit
                if getattr(args, 'list_examples', False):
                    actor_slug = actor_id.replace('/', '__')
                    input_dir = INPUTS_ROOT / actor_slug
                    if not input_dir.exists():
                        print(f'No examples directory found for actor: {actor_slug}')
                        sys.exit(2)
                    files = sorted([p.name for p in input_dir.glob('example-*.json')])
                    print('\n'.join(files))
                    sys.exit(0)

                # persist a copy of the result in a per-run folder: results/<actor_slug>/<ts>_<short_uuid>/
                try:
                    actor_slug = actor_id.replace('/', '__')
                    RESULTS_ROOT.mkdir(parents=True, exist_ok=True)
                    dest_dir = RESULTS_ROOT / actor_slug
                    dest_dir.mkdir(parents=True, exist_ok=True)
                    ts = __import__('datetime').datetime.utcnow().strftime('%Y%m%dT%H%M%SZ')
                    run_id = uuid.uuid4().hex[:8]
                    run_dir_name = f"{ts}_{run_id}"
                    run_dir = dest_dir / run_dir_name
                    run_dir.mkdir(parents=True, exist_ok=True)
                    ex_part = f"example-{args.example}" if args.example else 'live'

                    # If overwrite requested, remove prior run_dir(s) matching this example tag
                    if getattr(args, 'overwrite', False):
                        try:
                            for r in dest_dir.iterdir():
                                if r.is_dir() and ex_part in r.name:
                                    for p in r.glob('*'):
                                        try:
                                            p.unlink()
                                        except Exception:
                                            pass
                                    try:
                                        r.rmdir()
                                    except Exception:
                                        pass
                        except Exception:
                            pass

                    # save the main result file
                    out_path = run_dir / 'result.json'
                    with out_path.open('w', encoding='utf-8') as fh:
                        json.dump(result, fh, ensure_ascii=False, indent=2)
                    # write manifest inside the same run folder
                    manifest = {
                        'actor_id': actor_id,
                        'actor_slug': actor_slug,
                        'example': args.example,
                        'timestamp': ts,
                        'run_id': run_id,
                        'result_file': str(out_path.name)
                    }
                    manifest_path = run_dir / 'manifest.json'
                    with manifest_path.open('w', encoding='utf-8') as fh:
                        json.dump(manifest, fh, ensure_ascii=False, indent=2)
                    print('Saved run results to', run_dir)
                except Exception as e:
                    print('Warning: failed to save run result copy:', e)

        elif args.command == "get-last-run":
            result = client.get_last_run_results(
                actor_id=args.actor_id,
                status=args.status,
                output_format=args.format,
                results_dir=args.dir,
                max_items=args.max_items
            )

        elif args.command == "listen":
            run_input = load_input_json(args.input_json)
            if run_input is not None:
                result = client.listen_to_run_events(
                    actor_id=args.actor_id,
                    run_input=run_input
                )

        elif args.command == "create-webhook":
            result = client.create_webhook(
                actor_id=args.actor_id,
                event_types=args.events,
                request_url=args.url
            )
        elif args.command == 'actors':
            # list known actors from the actors_catalog.json if present
            source = getattr(args, 'source', str(ACTORS_CATALOG))
            try:
                with open(source, 'r', encoding='utf-8') as fh:
                    catalog = json.load(fh) or []
            except Exception as e:
                print('Failed to read actors catalog:', e)
                sys.exit(2)
            for entry in catalog:
                slug = entry.get('slug')
                name = entry.get('title') or entry.get('name') or ''
                print(f"{slug}\t{name}")
            sys.exit(0)

        elif args.command == 'examples':
            actor_param = getattr(args, 'actor_slug', None)
            if not actor_param:
                print('Please provide an actor slug to list examples for.', file=sys.stderr)
                sys.exit(2)
            actor_slug = actor_param.replace('/', '__')
            input_dir = INPUTS_ROOT / actor_slug
            if not input_dir.exists():
                print(f'No examples directory found for actor: {actor_slug}', file=sys.stderr)
                sys.exit(2)
            for p in sorted(input_dir.glob('example-*.json')):
                print(p.name)
            sys.exit(0)
            
    except Exception as e:
        print(f"❌ An unexpected error occurred: {e}", file=sys.stderr)
        sys.exit(1)

    # 5. Print the final summary
    if result:
        print("\n--- Summary ---")
        print(json.dumps(result, indent=2))
    else:
        print("Script finished, but no summary was generated (check for errors above).", file=sys.stderr)
        sys.exit(1)
