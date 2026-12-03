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

- TODO(verify): tool id for the Instagram search tool.
- TODO(verify): tool id for the TikTok search tool, if the user wants both platforms.

Do not add any other tool. If the request needs a different tool, stop and ask
the user before spending.

## Workflow

1. Turn the user's request into tool parameters. TODO(verify): confirm the
   parameter names for search query, platform, result limit and date range.
   Default to 20 results unless the user asks for another cap.
2. Plan and quote, the replacement for dry-run. Call `quote_tool` and show the
   user the calls, result caps and estimated cost.
3. Ask for confirmation whenever the estimate is over $0.25 or there is more
   than one paged call. Default cap: 20 results.
4. Call `run_tool`, then use `check_job` and `read_result` for large or slow
   results.
5. Save the raw result to `./agensi-results/social-discovery/<ts>/raw.json`.
6. Run the bundled script `social_clean.py` with arguments:

   `<raw result path> <output directory> [--top 10]`

   TODO(verify): confirm how the agent invokes bundled scripts and passes data (Step 0).

7. Summarize the results. TODO(verify): confirm the raw result field names
   before stating that a post is missing a metric. Use the sorted
   `results.csv` and `results.json` plus the printed top list.

## Error handling

- A failed use costs nothing. Retry once with smaller limits.
- Handle empty results by saying no posts were found; do not invent posts.
- Stop if a tool limit is hit and explain what remains to be done.

## Data rules

- Public business and creator data only. Do not request or expose personal
  emails or phone numbers.
- Use post text and reviews for analysis only.
- Respect blocks and rate limits.
