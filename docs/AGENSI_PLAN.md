# Plan: Turn apify-data-pipeline-and-scraper-integration into an Agensi skill pack

## For the implementing agent (read first)
- **Repo:** `apify-data-pipeline-and-scraper-integration` (Python). File:line references below were current on commit `87ab9c7`. Check them before editing.
- **Order:** Step 0 → 1 → 2 → 3 → 4 → 5. Steps 1 and 3 need no Agensi account, so start with them. Steps marked **[OWNER]** need the repo owner's Agensi account or approval. Stop and ask at those steps; never guess.
- **Do not guess Agensi tool ids, parameters or result field names.** Get them from `find_tools` (Step 0), or leave a clearly marked `TODO(verify)`.
- **Don't add:** extra features, a web UI, an MCP server (Agensi forbids skills that depend on your own server), or third-party Python dependencies in shipped scripts.
- **Done means** every item in "Verification" passes.
- **Sources** (re-read if anything conflicts): agensi.io/docs/packaging, /docs/skills-that-use-tools, /docs/tools-in-skills, /docs/tools, /docs/tool-limits, /docs/review-and-approval, /docs/what-you-can-sell, /docs/submit-from-your-agent, /docs/submit-on-the-website, /docs/pricing-your-skill, /learn/skill-md-format-reference, /tools?category=scrapers.

## Context
Agensi (agensi.io) invited this repo onto its skill marketplace, where skills can use Agensi-paid tools, including Apify scrapers. I checked Agensi's docs (36 pages). They change how the repo can be reused:

- **Bundled scripts cannot call Agensi tools.** Only the buyer's agent calls tools, through the Agensi MCP connector (`find_tools`, `quote_tool`, `run_tool`, `check_job`, `read_result`). A tool step is an instruction in SKILL.md, not code. (/docs/skills-that-use-tools)
- **Scripts run alone.** Each script is written to a temp file and run unchanged, so it can't import or read other package files. Data it needs must be inside it. Keep each script under about 20 KB. (/docs/packaging)
- **Apify comes as specific tools, not "run any actor".** Examples: `apify.google.serp.maps` at $0.078 per 10 results, `apify.meta-ads.library.search`. There are 25 Apify tools in total, alongside LinkedIn, Indeed, TikTok and Instagram tools from other providers. **A skill can use at most 10 tools.** Agensi adds tools to the list when their ids appear in SKILL.md, or they can be set on the submit form.
- **Format:** a ZIP. One SKILL.md per skill, 2–50 skills makes a pack. Frontmatter needs `name` and `description` (lowercase-hyphen `name` matching the folder fits every rule). Optional fields: `summary`, `version`, `tags`, `keywords`, `use_cases`. No venvs or site-packages.
- **Review:** an automated scan fails a skill for network calls combined with reading local data, for env-var harvesting, `os.system` and `shell=True`, and for obfuscation. Then an AI review, then a person approves. Listings may contain no outside links. They need 3–6 "what it does" claims that the files really do.
- **Pricing:** 70/30 split. Card payment from $5. Creators get no share of tool fees. Buyers approve tool spend per use or by limits.

**Decisions made:**
- The first listing is a **pack of 3 skills** built from the existing `tools/run_client_bundle.py` profiles: local lead finder, hiring intel, social discovery.
- **Fix the CLI's 3 real bugs** and keep it for users who bring their own Apify token.
- **Build the skill in a new `agensi-skill/` folder.**

## Step 0 [OWNER]: Check against the live platform (before writing Step 2's scripts)
1. The user connects the Agensi MCP to Claude Code (OAuth, `https://mcp.agensi.io/mcp/auth`) and turns on Creator Mode.
2. Call `find_tools` to choose and confirm **≤10 tool ids** across the 3 skills. For each, record the exact parameters, the result field names (e.g. `places`) and the unit price. Candidates:
   - **Leads:** `apify.google.serp.maps`, `litescrape.google.serp.maps` (cheaper), `agensi:google.serp.organic`
   - **Hiring:** `harvestapi.linkedin.search.jobs`, an Indeed jobs tool (id unknown)
   - **Social:** TikTok, Instagram and Facebook Apify tools (ids unknown)
3. Run each chosen tool once with small limits. Save the raw outputs to `agensi-skill/tests/fixtures/*.json` so the cleanup scripts are tested against real shapes.
4. Confirm how an agent hands data to a bundled script. The plan assumes the agent saves the tool result to a JSON file in the user's working directory and passes its path as an argument, with stdin as a fallback. Test this with a tiny script.

## Step 1: Fix the existing CLI (small, targeted)
- **`apify_wrapper.py:64-91`:** fix the if/else so the real `ApifyClient` is used when it is installed. Today the constructor always raises unless `ALLOW_FAKE_APIFY=1` is set.
- **`jobs.json`:** point all 16 `params_file` entries at the real `inputs/<folder>/01-*.json` files. `python tools/cli.py validate-inputs` should then pass.
- **`run.py:561-582` `--overwrite`:** match earlier run folders through `manifest.json`'s `example` field instead of the folder name (`<ts>_<uuid8>`), still using `tools/cli.py:archive_matching_run_dirs`.
- **Delete dead duplicates:** `apify_client.py` (it shadows the PyPI package; then simplify `_load_apify_client_class`) and `helpers/local_apify_client.py`. Also remove the unhandled `catalog` subcommand.
- **`requirements.txt`:** remove duplicate pins and unused packages (`requests`, `python-dotenv`), and add `colorama`.
- **Privacy:** remove `includeEmail: true` from `inputs/apimaestro-linkedin-profile-batch-scraper-no-cookies-required/02-*.json` and `04-*.json`.
- **Tests:** add one test per bug fix to `tests/test_combined_all_tests.py`.

## Step 2: Build the skill pack in `agensi-skill/`
```
agensi-skill/
  src/common.py            # shared helpers, the single source of truth (not shipped)
  src/<skill>.py           # per-skill cleanup logic (not shipped)
  pack/
    local-lead-finder/SKILL.md, scripts/leads_clean.py
    hiring-intel/SKILL.md,      scripts/jobs_clean.py
    social-discovery/SKILL.md,  scripts/social_clean.py
    shared/cost-and-safety.md  # rules all three skills follow
  build.py                 # copies common.py into each script, checks it, writes dist/*.zip
  tests/                   # pytest, fixtures from Step 0
```

**Each SKILL.md has the same sections:**
- Frontmatter: `name`, `description`, `summary`, `version`, `tags`, `use_cases`.
- When to use the skill.
- `## Tools`: the exact ids.
- The workflow:
  1. Turn the user's request into tool parameters. The defaults and examples come from the repo's tested inputs, e.g. `inputs/compass-crawler-google-places/*.json` and `inputs/valig-indeed-jobs-scraper/*.json`, plus `docs/actor_schemas.jsonl`.
  2. **Plan and quote, the replacement for dry-run.** Call `quote_tool` and show the user the calls, result caps and estimated cost.
  3. **Ask for confirmation** whenever the estimate is over $0.25 or there is more than one paged call. Default cap: 20 results.
  4. Call `run_tool`, then `check_job` and `read_result` for large or slow results.
  5. Save the raw result to `./agensi-results/<skill>/<ts>/raw.json`.
  6. Run the cleanup script.
  7. Summarize the results for the user.
- Error handling: a failed use costs nothing; retry once with smaller limits; handle empty results; stop if a limit is hit.
- Data rules: business data only, no personal emails or phone numbers, use reviews for analysis only, respect blocks.

**Cleanup scripts:** standard library only, no network, under 20 KB each. Each takes `raw.json` (or stdin) and an output directory, and writes:
- `results.csv` (nested values flattened, reusing the approach in `apify_wrapper.py:_save_results`, without its in-place modification bug)
- `results.json`
- `manifest.json` (reusing `run.py:548-602`'s fields: tool ids, params, counts, timestamp, cost estimate)
- an appended line in `./agensi-results/history.jsonl`, which is the run history

**Per-skill logic:**
- **Leads:** normalize places; set `website_present` and `contact_signal` (the `docs/samples/sample_lead_generation_output.json` schema); remove duplicates by name and address; option to filter for "no website".
- **Hiring:** normalize job postings across sources (`sample_hiring_intel_output.json` schema), remove duplicates by title, company and location, and print counts by company and title.
- **Social:** normalize posts (`sample_social_discovery_output.json` schema), compute `engagement_score`, and list the top N.

**`build.py`** inlines `src/common.py` into each shipped script. It checks:
- 3 or more SKILL.md files, each with `name`, `description` and `name` == folder name
- 10 or fewer distinct tool ids across the pack
- no outside links in SKILL.md
- scripts under 20 KB, standard library imports only, no `os.system`, `subprocess`, `shell=True`, `os.environ` or network modules

Then it zips `pack/` into `dist/apify-data-pipeline-pack-<version>.zip`.

## Step 3: Tests (`agensi-skill/tests/`)
- Each cleanup script against the real fixtures from Step 0: field mapping, duplicate removal, CSV flattening, empty input, malformed input, manifest and history output.
- A test that runs `build.py`'s checks on the built ZIP. It doubles as a local pre-check for the Agensi scan.
- The existing suite keeps passing: `python -m pytest -q`.

## Step 4: Docs and listing
- **README.md:** add an "Agensi skill pack" section, make the commands work on Linux/macOS as well as PowerShell, and rename the old "Apify_Handler" references.
- **`agensi-skill/LISTING.md`** holds the text to paste into the listing:
  - title (60 characters or fewer)
  - summary (300 characters or fewer)
  - 3–6 "what it does" claims, each backed by real files
  - tags, keywords, use cases
  - no outside links
- **Price:** **$9 one-time** at launch. That is above the $5 card threshold and in line with comparable listings ($5–$29). The price can change at any time without review.

## Step 5 [OWNER]: Publish (the owner approves each outward step)
1. Ask the agent to "Publish this skill to Agensi" through the connector (`submit_skill` with `features` and `agensi_tools`), or upload the ZIP at `/dashboard/submit`.
2. Review the preview, then submit for review (usually a few hours, up to 48h).
3. Payouts (Stripe Connect or USDC) must be set up first for a paid listing.

## Verification
1. `python -m pytest -q` in the repo root and in `agensi-skill/`.
2. `python tools/cli.py validate-inputs` reports 0 missing; `python run.py run --job instagram_hashtag_scrape --dry-run` exits 0.
3. With a real `APIFY_TOKEN`, run one small live run (`--max-items 5`). It no longer crashes.
4. `python agensi-skill/build.py` passes every check and writes the ZIP.
5. **End to end:** install the built pack locally as a Claude Code skill with the Agensi connector on. Run one request per skill, e.g. "find 10 dentists in Austin without websites". Check that the agent quotes the cost, asks before spending, runs the tool, and writes `results.csv`, `manifest.json` and `history.jsonl`.
6. After submitting, check the security scan score and fix any warnings before the person reviews it.
