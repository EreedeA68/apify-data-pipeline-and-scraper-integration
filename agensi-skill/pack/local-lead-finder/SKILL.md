---
name: local-lead-finder
description: Find local business leads with Agensi scraper tools, flag missing websites, and write clean CSV and JSON results.
summary: Quote and run a places scraper, then normalize, deduplicate and filter business leads.
version: 0.1.0
tags: [leads, local-business, places]
use_cases:
  - Find dentists in Austin that do not have a website
  - Build a deduplicated list of nearby service businesses
---

# Local Lead Finder

Use this skill when the user wants a list of local businesses, especially when
they want to find businesses without websites or need a clean lead list.

## Tools

- `apify.google.serp.maps` — Google Maps / places scraper for local business leads.

Do not add any other tool. If the request needs a different tool, stop and ask
the user before spending.

### Tool parameters

Body:

- `searchStringsArray` (list of strings, required): the search phrases, such as a
  trade plus a place.
- `locationQuery` (string): the city, region or ZIP to search.
- `website` (string): `allPlaces`, `withoutWebsite` or `withWebsite`. For "no
  website" requests use `withoutWebsite`; places filtered by the tool are not
  charged.
- `maxCrawledPlaces` (integer): keep each call at 20 results or fewer.
- `maxCrawledPlacesPerSearch` (integer): per-search cap, also 20 or fewer.
- `scrapeContacts` (boolean): default `false`.
- `maxReviews` (integer): use `0` unless reviews are explicitly needed.
- `skipClosedPlaces` (boolean): default `true`.

Required query parameters:

- `memory`: `1024`
- `timeout`: `90`
- `maxTotalChargeUsd`: size this to the request, not the 1.00 maximum:
  `min(1, 0.03 + 0.0078 * results)`. For 20 results that is 0.19 after
  rounding.
- `maxItems`: at most 20

The quote holds this amount, so a tight cap keeps quotes realistic and avoids
needless confirmation prompts.

Cost: $0.0078 per result plus the actor start cost. A real 2-row test cost
$0.0235.

Partial results: a result can end with a row that contains only `_meta`, for
example status `stopped` with a message. The cleanup script skips that row, sets
partial to true in the manifest, and prints a warning. Tell the user the result
is partial and what remains.

## Workflow

1. Turn the user's request into tool parameters. Use `searchStringsArray`,
   `locationQuery`, `website`, `maxCrawledPlaces`, `maxCrawledPlacesPerSearch`,
   `scrapeContacts: false`, `maxReviews: 0` and `skipClosedPlaces: true`. Use
   `website: "withoutWebsite"` for no-website requests. Default to 20 results
   unless the user asks for another cap.
2. Plan and quote, the replacement for dry-run. Call `quote_tool` and show the
   user the calls, result caps and estimated cost.
3. Ask for confirmation whenever the estimate is over $0.25 or there is more
   than one paged call. Default cap: 20 results.
4. Call `run_tool`, then use `check_job` and `read_result` for large or slow
   results.
5. Save the raw result to `./agensi-results/local-lead-finder/<ts>/raw.json`.
6. Run the bundled script `leads_clean.py` with arguments:

   `<raw result path> <output directory>`

   Agensi runs bundled scripts exactly as shipped, from a temporary file.
7. Summarize the results using the normalized fields in results.csv and
   results.json: company_name, address, location, website, phone, rating,
   review_count, categories, maps_url, record_id and source. Mention partial
   results when the manifest says partial is true.

## Error handling

- A failed use costs nothing. Retry once with smaller limits.
- Handle empty results by saying no leads were found; do not invent leads.
- Stop if a tool limit is hit and explain what remains to be done.
- If the manifest says partial is true, report the rows that were returned and
  explain that the run stopped early.

## Data rules

- Business data only. Do not request or expose personal emails or phone numbers.
- Business phone numbers returned by the Maps tool may be kept.
- Use reviews for analysis only.
- Respect blocks and rate limits.
