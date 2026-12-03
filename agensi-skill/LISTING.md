# Agensi listing text

## Title

Local Leads, Hiring Intel & Social Trends Pack

## Summary

Find local businesses without websites, merge LinkedIn and Indeed job postings without duplicates, and rank TikTok and Instagram posts by engagement. Each skill quotes the cost before spending, writes clean CSV and JSON, keeps a run history, and flags stopped tool results as partial.

## What it does

1. Finds local businesses without websites, using Google Maps.
2. Merges LinkedIn and Indeed job postings and removes duplicates.
3. Ranks TikTok and Instagram posts by engagement.
4. Quotes the cost before spending and asks for confirmation on larger or multi-call runs.
5. Exports clean CSV and JSON plus a run history.
6. Removes personal emails and phone numbers from social data.

## Tags

`leads`, `local-business`, `hiring`, `jobs`, `social-media`, `tiktok`, `instagram`, `linkedin`, `data-export`, `apify`

## Keywords

`local leads`, `business leads`, `job postings`, `hiring trends`, `social engagement`, `TikTok`, `Instagram`, `LinkedIn`, `Indeed`, `Google Maps`

## Use cases

1. Find dentists or other local businesses without websites.
2. Build a deduplicated list of nearby service businesses.
3. Compare hiring demand for a role across companies.
4. Build a deduplicated list of recent job postings.
5. Find top-performing public posts for a hashtag.
6. Compare engagement across Instagram and TikTok posts.
7. Export clean CSV and JSON for analysis.
8. Keep a run history of quoted and completed scrapes.

## Tools this pack uses

| Tool id | Used for | Price |
| --- | --- | --- |
| `apify.google.serp.maps` | Local business leads | $0.0078 per result plus an actor start cost |
| `apify.linkedin.search.jobs` | LinkedIn job postings | $0.0013 per result |
| `everyinfra:indeed.search` | Indeed job postings | $0.0181 per 10 results |
| `apify:apidojo.tiktok-scraper` | TikTok posts | $0.039 per 100 results |
| `apify:apify.instagram-hashtag-scraper` | Instagram posts and reels | $0.0206 per 10 results |

The Maps actor also charges a start cost; a real 2-row test cost $0.0235.

Buyers pay tool costs from their own Agensi balance, separately from the skill
price. Failed calls cost nothing.

## Known limits

- Maps calls have a 90-second limit and may return partial results. The skill
  skips the control row, marks the manifest partial, and prints a warning.
- LinkedIn scraping can be flaky. Retry once with smaller limits.
- Instagram jobs take 1 to 5 minutes. The agent calls `check_job` repeatedly with
  the job id until the status is done.

## Price

$9 one-time.

## Reviewer mapping (do not paste)

- Claim 1: `pack/local-lead-finder/SKILL.md` and
  `pack/local-lead-finder/scripts/leads_clean.py`.
- Claim 2: `pack/hiring-intel/SKILL.md` and
  `pack/hiring-intel/scripts/jobs_clean.py`.
- Claim 3: `pack/social-discovery/SKILL.md` and
  `pack/social-discovery/scripts/social_clean.py`.
- Claim 4: the `## Workflow` sections in all three `SKILL.md` files.
- Claim 5: `src/common.py` and the generated scripts under `pack/*/scripts/`.
- Claim 6: `pack/social-discovery/scripts/social_clean.py`.
