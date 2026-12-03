---
name: social-discovery
description: Search public social posts with Agensi tools, score engagement, and report the top posts for a topic.
summary: Quote and run social search tools, then normalize posts, score engagement and list the top results.
version: 0.1.0
tags: [social, engagement, discovery]
use_cases:
  - Find top-performing public posts for a hashtag
  - Compare engagement across Instagram and TikTok posts
---

# Social Discovery

Use this skill when the user wants to discover public social posts for a topic,
hashtag, account, or campaign and compare their engagement.

## Tools

- `apify:apidojo.tiktok-scraper` — TikTok posts by hashtag or keyword.
- `apify:apify.instagram-hashtag-scraper` — Instagram hashtag posts or reels.

Do not add any other tool. If the request needs a different tool, stop and ask
the user before spending.

### TikTok tool parameters

Body:

- `hashtags` (list of strings) or `keywords` (list of strings): provide at least
  one of them.
- `maxItems` (integer): keep the request small, default 20.
- `location` (string): ISO country code, when the user asks for a country.
- `sortType` (string): the result order, when the user asks for one.
- `dateRange` (string): the posting window, when the user asks for one.

No extra query parameters are required by the connector for this tool. The
`maxItems` body field controls spend.

Cost: $0.039 per 100 results.

### Instagram tool parameters

Body:

- `hashtags` (list of strings, required): use one hashtag per call because the
  result limit applies to each hashtag.
- `resultsType` (string): `posts` or `reels`.
- `resultsLimit` (integer): keep the request small, default 20.

No extra query parameters are required by the connector for this tool. The
`resultsLimit` body field controls spend.

Cost: $0.0206 per 10 results.

The Instagram tool is slow. `run_tool` returns a job id, so call `check_job`
repeatedly with the job id (each call waits up to 20 seconds) until the status
is done; Instagram jobs usually take 1 to 5 minutes in total.

### Partial results

If a job times out or returns fewer posts than requested, the cleanup script
marks the manifest partial and prints a warning. Report the actual count and say
what was not retrieved.

## Engagement score

The cleanup script sorts posts by:

`engagement_score = likes + 2 * comments + 3 * shares`

Comments count twice and shares count three times because they take more effort
than a like. Missing metrics count as zero.

## Workflow

1. Turn the user's request into tool parameters. Use `hashtags` or `keywords`,
   `maxItems`, `location`, `sortType` and `dateRange` for TikTok. Use a single
   `hashtags` entry, `resultsType` and `resultsLimit` for Instagram. Default to
   20 results unless the user asks for another cap.
2. Plan and quote, the replacement for dry-run. Call `quote_tool` and show the
   user the calls, result caps and estimated cost.
3. Ask for confirmation whenever the estimate is over $0.25 or there is more
   than one paged call. Default cap: 20 results.
4. Call `run_tool`, then use `check_job` and `read_result` for large or slow
   results. For Instagram, call `check_job` repeatedly with the job id before
   reading the result.
5. Save the raw result to `./agensi-results/social-discovery/<ts>/raw.json`.
6. Run the bundled script `social_clean.py` with arguments:

   `<raw result path> <output directory> [--platform tiktok|instagram] [--top 10]`

   Agensi runs bundled scripts exactly as shipped, from a temporary file. The
   script detects the platform from the result shape, or `--platform` forces
   one.
7. Summarize the results using the sorted results.csv and results.json plus the
   printed top list. Use the normalized fields: account, post_url, caption,
   likes, comments, shares, views, posted_at, platform, record_id and
   engagement_score. Mention partial results when the manifest says partial is
   true.

## Error handling

- A failed use costs nothing. Retry once with smaller limits.
- Handle empty results by saying no posts were found; do not invent posts.
- Stop if a tool limit is hit and explain what remains to be done.
- If the manifest says partial is true, report the posts that were returned and
  explain that the run stopped early.

## Data rules

- Public business and creator data only. Never output personal emails or phone
  numbers from social data. The cleanup script drops channel.emails,
  channel.phones, emails and phones, and removes email addresses and phone
  numbers from captions.
- Use post text and reviews for analysis only.
- Respect blocks and rate limits.
