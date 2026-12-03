# Cost and safety rules

These rules apply to every skill in the pack.

- Plan and quote before spending. Call `quote_tool` and show the tool calls,
  result caps and estimated cost.
- Ask for confirmation whenever the estimate is over $0.25 or there is more than
  one paged call.
- Default cap: 20 results. Use smaller caps when the user asks a narrow question.
- Save the raw tool result before cleanup, under
  `./agensi-results/<skill>/<ts>/raw.json`.
- A failed use costs nothing. Retry once with smaller limits.
- Handle empty results honestly and never invent records.
- Stop when a tool limit is reached and explain what remains to be done.
- Business data only. Do not request or expose personal emails or phone numbers.
- Use reviews and public post text for analysis only.
- Respect blocks and rate limits.
