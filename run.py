# run.py
import os
import sys
import json
import argparse
import uuid
from pathlib import Path
from apify_wrapper import ApifyClientWrapper # Import the class
from typing import Union

# Optional color support on Windows terminals
try:
    import colorama
    colorama.init()
except Exception:
    colorama = None

# inputs & results root
REPO_ROOT = Path(__file__).resolve().parent
INPUTS_ROOT = REPO_ROOT / 'inputs'
RESULTS_ROOT = REPO_ROOT / 'results'
DOCS_DIR = REPO_ROOT / 'docs'
ACTORS_CATALOG = DOCS_DIR / 'actors_catalog.json'


# Note: API token must be provided via environment variables: APIFY_TOKEN or APIFY_API_TOKEN


def resolve_actor_folder(actor_identifier: str) -> str:
    """Resolve the inputs folder name for an actor identifier or slug.

    Accepts either an actor id (username/actor-name) or a slug (username__actor-name).
    This function now deterministically computes a vendor-preserving folder name
    without relying on an external mapping file. The vendor (username) portion has
    underscores converted to hyphens and is joined to the actor part with a hyphen.
    Examples:
      - 'apify/facebook-posts-scraper' -> 'apify-facebook-posts-scraper'
      - 'xmiso_scrapers__businesses-without-websites' -> 'xmiso-scrapers-businesses-without-websites'
    """
    if not actor_identifier:
        return ''

    # If given as actor id (username/actor-name), split on '/'
    if '/' in actor_identifier:
        vendor, rest = actor_identifier.split('/', 1)
        vendor_norm = vendor.replace('_', '-')
        return f"{vendor_norm}-{rest}"

    # If given as slug form username__actor-name, split on '__'
    if '__' in actor_identifier:
        vendor, rest = actor_identifier.split('__', 1)
        vendor_norm = vendor.replace('_', '-')
        return f"{vendor_norm}-{rest}"

    # Fallback: replace common separators with hyphens
    return actor_identifier.replace('__', '-').replace('/', '-').replace('_', '-')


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

    # If no args provided, present an interactive menu (default)
    if not raw:
        # interactive menu will build a raw argv equivalent and fall back to plain input if questionary unavailable
        try:
            import questionary
        except Exception:
            questionary = None

        # load jobs mapping to present friendly names
        jobs_file_path = Path('jobs.json')
        jobs_map = {}
        if jobs_file_path.exists():
            try:
                jobs_map = json.loads(jobs_file_path.read_text(encoding='utf-8'))
            except Exception:
                jobs_map = {}

        if jobs_map:
            # Prefer richer interactive libraries when available
            try:
                from InquirerPy import inquirer as inquirer_py  # fuzzy select
                INQUIRER_AVAILABLE = True
            except Exception:
                INQUIRER_AVAILABLE = False

            try:
                from rich.console import Console
                from rich.table import Table
                RICH_AVAILABLE = True
                console = Console()
            except Exception:
                RICH_AVAILABLE = False

            # Build choice structures. Labels for selection are compact (title only).
            inquirer_choices = []
            q_choices = []
            entries = []  # keep actor_id, slug, title for table printing
            for jn, jv in sorted(jobs_map.items()):
                actor_id = jv.get('actor_id', '(no actor_id)')
                title = jv.get('title', jn)
                actor_slug = actor_id.split('/')[-1] if isinstance(actor_id, str) and '/' in actor_id else actor_id
                entries.append((jn, title, actor_id, actor_slug))
                # selection labels include actor id in brackets for clarity
                label = f"{title}  [{actor_id}]"
                inquirer_choices.append({"name": label, "value": jn})
                try:
                    q_choices.append(questionary.Choice(title=label, value=jn))
                except Exception:
                    q_choices.append(label)

            # Skip printing a rich table for now; rely on interactive pickers (InquirerPy/questionary)
            # or the simple numbered fallback for listing jobs. This avoids overlapping UIs.

            # Selection: prefer InquirerPy fuzzy picker, then questionary autocomplete/select, then fallback to input list
            sel = None
            if INQUIRER_AVAILABLE:
                try:
                    sel = inquirer_py.fuzzy(message="Select the job to run:", choices=inquirer_choices, max_height=20).execute()
                except Exception:
                    sel = None

            if sel is None and questionary:
                try:
                    if len(q_choices) > 30 and hasattr(questionary, 'autocomplete'):
                        sel = questionary.autocomplete('Select the job to run (type to filter):', choices=q_choices, ignore_case=True).ask()
                    else:
                        sel = questionary.select('Select the job to run:', choices=q_choices).ask()
                except Exception:
                    sel = None

            if sel is None:
                # fallback simple numbered prompt
                print('Interactive mode (text selection).')
                items = sorted(jobs_map.items())
                for i, (jn, jv) in enumerate(items, start=1):
                    actor = jv.get('actor_id', '')
                    title = jv.get('title', jn)
                    print(f"  {i}) {title}  [{actor}]")
                sel_in = input('Enter job number: ')
                try:
                    sel_idx = int(sel_in.strip()) - 1
                    sel = items[sel_idx][0]
                except Exception:
                    print('Invalid selection, aborting.')
                    sys.exit(1)

            if sel is None:
                print('Aborted.')
                sys.exit(1)

            job_name = sel if isinstance(sel, str) else str(sel)
            job = jobs_map.get(job_name, {})
            actor_id = job.get('actor_id')
            title = job.get('title', job_name)

            # list presets from inputs/<actor_folder>/ (resolve via mapping when present)
            actor_slug = actor_id.replace('/', '__') if actor_id else None
            actor_folder = resolve_actor_folder(actor_id) if actor_id else None
            presets = []
            if actor_folder:
                folder = INPUTS_ROOT / actor_folder
                if folder.exists():
                    presets = sorted([p.name for p in folder.glob('*.json')])

            if presets:
                # Prefer InquirerPy or questionary for preset picking as well
                sel_p = None
                prompt_title = title if title else job_name
                prompt_message = f"Select the input file to run for '{prompt_title}':"

                if INQUIRER_AVAILABLE:
                    try:
                        # simple select is fine for presets
                        sel_p = inquirer_py.select(message=prompt_message, choices=[{'name': p, 'value': p} for p in presets]).execute()
                    except Exception:
                        sel_p = None
                if sel_p is None and questionary:
                    try:
                        sel_p = questionary.select(prompt_message, choices=presets).ask()
                    except Exception:
                        sel_p = None

                if sel_p is None:
                    print('Aborted.')
                    sys.exit(1)

                # try to detect example-N.json or 01-name.json form to get index, else pass as input_json
                example_idx = None
                # example-<n>.json
                if sel_p.startswith('example-') and sel_p.endswith('.json'):
                    try:
                        example_idx = int(sel_p.split('example-')[-1].split('.json')[0])
                    except Exception:
                        example_idx = None
                # OR numeric-prefixed like 01-name.json
                elif len(sel_p) >= 6 and sel_p[0:2].isdigit() and sel_p[2] == '-' and sel_p.endswith('.json'):
                    try:
                        example_idx = int(sel_p[0:2])
                    except Exception:
                        example_idx = None

                if example_idx:
                    raw = ['run', '--job', job_name, '--example', str(example_idx)]
                else:
                    # pass the chosen file path (use resolved folder)
                    raw = ['run', '--job', job_name, '--input_json', str(INPUTS_ROOT / actor_folder / sel_p)]
            else:
                # no presets found — run mapped job using its params_file if present
                raw = ['run', '--job', job_name]

        else:
            # fallback simple numbered prompt if questionary is not installed or jobs.json missing
            print('Interactive mode (fallback).')
            if jobs_map:
                items = sorted(jobs_map.items())
                for i, (jn, jv) in enumerate(items, start=1):
                    actor = jv.get('actor_id', '')
                    title = jv.get('title', jn)
                    print(f"  {i}) {title} — {actor}")
                sel = input('► ')
                try:
                    sel_idx = int(sel.strip()) - 1
                    job_name = items[sel_idx][0]
                except Exception:
                    print('Invalid selection, aborting.')
                    sys.exit(1)
                job = jobs_map.get(job_name, {})
                actor_id = job.get('actor_id')
                actor_slug = actor_id.replace('/', '__') if actor_id else None
                actor_folder = resolve_actor_folder(actor_id) if actor_id else None
                presets = []
                if actor_folder:
                    folder = INPUTS_ROOT / actor_folder
                    if folder.exists():
                        presets = sorted([p.name for p in folder.glob('*.json')])
                if presets:
                    for i, n in enumerate(presets, start=1):
                        print(f"  {i}) {n}")
                    selp = input('► ')
                    try:
                        selp_idx = int(selp.strip()) - 1
                        sel_p = presets[selp_idx]
                    except Exception:
                        print('Invalid selection, aborting.')
                        sys.exit(1)
                    if sel_p.startswith('example-') and sel_p.endswith('.json'):
                        try:
                            example_idx = int(sel_p.split('example-')[-1].split('.json')[0])
                            raw = ['run', '--job', job_name, '--example', str(example_idx)]
                        except Exception:
                            raw = ['run', '--job', job_name, '--input_json', str(INPUTS_ROOT / actor_folder / sel_p)]
                    else:
                        raw = ['run', '--job', job_name, '--input_json', str(INPUTS_ROOT / actor_folder / sel_p)]
                else:
                    raw = ['run', '--job', job_name]
    known_cmds = {"run", "get-last-run", "listen", "create-webhook", "actors", "examples"}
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
    examples_epilog = (
        "Examples:\n"
        "  # shorthand: run actor with example index (convenient for clients)\n"
        "  python run.py apify/facebookscraper example 1\n\n"
        "  # explicit: list examples for an actor\n"
        "  python run.py examples apify__facebookscraper\n\n"
        "  # run a mapped job from jobs.json\n"
        "  python run.py run --job my_job_name\n\n"
        "  # dry-run to validate inputs without calling Apify\n"
        "  python run.py run --actor_id apify/facebookscraper --example 1 --dry-run\n"
    )
    parser = argparse.ArgumentParser(
        description="CLI Driver for the ApifyClientWrapper.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=examples_epilog,
    )
    subparsers = parser.add_subparsers(dest="command", required=True, help="The command to execute.")

    # (no config subcommand — tokens must be provided via environment variables)

    # --- 'run' command ---
    # new behavior: run by job name using a mapping file (jobs.json by default).
    run_parser = subparsers.add_parser("run", help="Run a named job from a jobs file and get results.")
    run_parser.add_argument("--job", help="The job name as defined in the jobs file (e.g., 'instagram_hashtag_scrape').")
    # convenience positional actor id for simpler UX (backwards-compatible)
    run_parser.add_argument("--actor_id", help="(Backwards-compatible) The ID of the actor to run (e.g., 'username/actor-name').")
    run_parser.add_argument("--jobs-file", default='jobs.json', help="Path to the jobs mapping file (default: jobs.json)")
    # backwards-compatible direct mode (actor_id + input_json). if provided, these will be used
    # when --job is not supplied.
    run_parser.add_argument("--input_json", help="(Backwards-compatible) Path to the input JSON file for the actor run.")
    run_parser.add_argument("--format", choices=['json', 'csv'], default='json', help="Output format for results (default: json).")
    run_parser.add_argument("--dir", default='results', help="Directory to save results (default: results).")
    run_parser.add_argument('--example', type=int, default=None, help='Example index (1-based) to use from inputs/<actor_slug>/example-<n>.json')
    run_parser.add_argument('--overwrite', action='store_true', help='If set, remove prior result/manifest files for this actor/example before saving the new result')
    run_parser.add_argument("--max-items", type=int, default=None, help="Limit number of items to fetch (passed to wrapper).")
    run_parser.add_argument('--list-examples', action='store_true', help='List available example files for the provided actor and exit')
    run_parser.add_argument('--dry-run', action='store_true', help='Validate inputs and show what would run without calling Apify')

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

    # --- 'actors' command ---
    actors_parser = subparsers.add_parser("actors", help="List known actors from docs/actors_catalog.json")
    actors_parser.add_argument("--source", default=str(ACTORS_CATALOG), help="Path to actors catalog (default: docs/actors_catalog.json)")

    # --- 'examples' command ---
    examples_parser = subparsers.add_parser("examples", help="List example files for a given actor slug (reads inputs/<slug>/)")
    examples_parser.add_argument("actor_slug", help="Actor slug (e.g., apify__facebookscraper) or actor id (username/actor-name)")

    return parser.parse_args(raw)


if __name__ == "__main__":
    # Parse args first. Only require APIFY token for commands that actually call the API.
    args = main()
    result = None

    # Commands that require an authenticated Apify client
    needs_client = {"get-last-run", "listen", "create-webhook"}
    client = None
    require_client = args.command in needs_client or (args.command == 'run' and not getattr(args, 'dry_run', False))
    if require_client:
        # 1. get api token from environment only
        api_token = os.getenv('APIFY_TOKEN') or os.getenv('APIFY_API_TOKEN')
        if not api_token:
            print("❌ Error: APIFY_TOKEN or APIFY_API_TOKEN environment variable not set.", file=sys.stderr)
            print("(Windows) setx APIFY_TOKEN \"your_token_here\"", file=sys.stderr)
            sys.exit(1)
        else:
            print("Using APIFY token from environment for Apify authentication")

        # 2. initialize client
        try:
            client = ApifyClientWrapper(token=api_token)
        except ValueError as e:
            print(f"❌ Error initializing client: {e}", file=sys.stderr)
            sys.exit(1)

    # 4. execute the correct command
    try:
        if args.command == "run":
            params_file = None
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

                # If user specified an example index, prefer that example file under inputs/<actor_slug>/
                run_input = None
                example_file_path = None
                if args.example:
                    actor_slug = actor_id.replace('/', '__')
                    actor_folder = resolve_actor_folder(actor_id)
                    # prefer explicit example-N file, fall back to numeric-indexed files like 01-name.json
                    candidate = INPUTS_ROOT / actor_folder / f'example-{args.example}.json'
                    example_file_path = candidate
                    if not candidate.exists():
                        # try numeric index pattern
                        try:
                            idx = int(args.example)
                            pattern = f"{idx:02d}-*.json"
                            candidates = list((INPUTS_ROOT / actor_folder).glob(pattern))
                            if candidates:
                                candidate = candidates[0]
                                example_file_path = candidate
                        except Exception:
                            pass
                    if not candidate.exists():
                        # try to auto-populate examples using tools.cli if available (tools expects slug)
                        try:
                            import tools.cli as tools_cli
                            ns = argparse.Namespace(use_archived=False, actor=actor_slug, count=6, force=False, dry_run=False)
                            tools_cli.cmd_populate_examples(ns)
                        except Exception:
                            pass
                    if candidate.exists():
                        run_input = load_input_json(str(candidate))
                        if run_input is None:
                            sys.exit(1)
                if run_input is None:
                    run_input = load_input_json(params_file)
                    if run_input is None:
                        sys.exit(1)
            else:
                # Backwards-compatible path: accept --actor_id with either --input_json or --example
                if not args.actor_id:
                    print("❌ Error: Either --job or --actor_id must be provided.", file=sys.stderr)
                    sys.exit(1)
                actor_id = args.actor_id
                run_input = None
                example_file_path = None
                # allow actor + example shorthand in direct mode
                if args.example:
                    actor_slug = actor_id.replace('/', '__')
                    actor_folder = resolve_actor_folder(actor_id)
                    candidate = INPUTS_ROOT / actor_folder / f'example-{args.example}.json'
                    example_file_path = candidate
                    if not candidate.exists():
                        # try numeric index pattern (01-name.json)
                        try:
                            idx = int(args.example)
                            pattern = f"{idx:02d}-*.json"
                            matches = list((INPUTS_ROOT / actor_folder).glob(pattern))
                            if matches:
                                candidate = matches[0]
                                example_file_path = candidate
                        except Exception:
                            pass
                    if not candidate.exists():
                        try:
                            import tools.cli as tools_cli
                            ns = argparse.Namespace(use_archived=False, actor=actor_slug, count=6, force=False, dry_run=False)
                            tools_cli.cmd_populate_examples(ns)
                        except Exception:
                            pass
                    if candidate.exists():
                        run_input = load_input_json(str(candidate))
                        if run_input is None:
                            sys.exit(1)
                # fallback to explicit input_json
                if run_input is None:
                    if not args.input_json:
                        print("❌ Error: Provide --input_json or --example when using --actor_id.", file=sys.stderr)
                        sys.exit(1)
                    run_input = load_input_json(args.input_json)
                    example_file_path = Path(args.input_json)
                    if run_input is None:
                        sys.exit(1)

            # If user only wanted to list examples, show them numbered and exit
            if getattr(args, 'list_examples', False):
                actor_slug = actor_id.replace('/', '__')
                actor_folder = resolve_actor_folder(actor_id)
                input_dir = INPUTS_ROOT / actor_folder
                if not input_dir.exists():
                    print(f'No examples directory found for actor: {actor_slug}')
                    sys.exit(2)
                # list both legacy example-*.json and numeric-prefixed files like 01-name.json
                files = sorted(list({p.name: p for p in input_dir.glob('example-*.json')}.values()) + list(input_dir.glob('[0-9][0-9]-*.json')))
                for i, p in enumerate(files, start=1):
                    print(f"{i}) {p.name}")
                sys.exit(0)

            # If dry-run, print a short preview of what would run and exit (no API calls, no result writing)
            if getattr(args, 'dry_run', False):
                print(f"Dry-run: actor_id={actor_id}")
                if example_file_path:
                    print(f"Example file: {example_file_path}")
                else:
                    print(f"Params file used: {params_file if params_file else args.input_json}")
                # show 1-3 lines preview of the JSON input
                try:
                    pretty = json.dumps(run_input, ensure_ascii=False, indent=2)
                    lines = [l for l in pretty.splitlines() if l.strip()][:3]
                    print("Preview:")
                    for l in lines:
                        print(l)
                except Exception:
                    print('Preview: (failed to pretty-print input)')
                sys.exit(0)

            # Execute the run (live by default)
            result = client.run_actor_and_get_results(
                actor_id=actor_id,
                run_input=run_input,
                output_format=args.format,
                results_dir=args.dir,
                max_items=args.max_items
            )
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
                        # Instead of deleting prior run dirs, archive them to a backups location
                        from tools.cli import archive_matching_run_dirs

                        archive_matching_run_dirs(dest_dir, ex_part, actor_slug, backups_root=RESULTS_ROOT / 'backups_auto')
                    except Exception:
                        # fallback: try best-effort removal
                        try:
                            for r in dest_dir.iterdir():
                                if not r.is_dir():
                                    continue
                                matches = ex_part in r.name
                                manifest_path = r / 'manifest.json'
                                if manifest_path.exists():
                                    try:
                                        with manifest_path.open('r', encoding='utf-8') as mf:
                                            example = json.load(mf).get('example')
                                        run_tag = f"example-{example}" if example is not None else 'live'
                                        matches = run_tag == ex_part
                                    except Exception:
                                        pass
                                if matches:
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
            # Print only the resolved (vendor-preserving) actor folder name, one per line.
            # This avoids printing slug or extra metadata and matches the user's requested format.
            seen = set()
            for entry in catalog:
                slug = entry.get('slug')
                if not slug:
                    continue
                folder = resolve_actor_folder(slug)
                if folder and folder not in seen:
                    print(folder)
                    seen.add(folder)
            sys.exit(0)

        elif args.command == 'examples':
            actor_param = getattr(args, 'actor_slug', None)
            if not actor_param:
                print('Please provide an actor slug to list examples for.', file=sys.stderr)
                sys.exit(2)
            actor_slug = actor_param.replace('/', '__')
            actor_folder = resolve_actor_folder(actor_param)
            input_dir = INPUTS_ROOT / actor_folder
            if not input_dir.exists():
                print(f'No examples directory found for actor: {actor_slug}', file=sys.stderr)
                sys.exit(2)
            # include legacy example-*.json and numeric-prefixed files like 01-name.json
            files_map = {p.name: p for p in input_dir.glob('example-*.json')}
            for p in input_dir.glob('[0-9][0-9]-*.json'):
                files_map.setdefault(p.name, p)
            files = sorted(files_map.values())
            for i, p in enumerate(files, start=1):
                print(f"{i}) {p.name}")
            sys.exit(0)
        # no config handling here; token must be set in environment
            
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
