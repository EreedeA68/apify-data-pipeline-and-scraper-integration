# apify/facebook-posts-scraper

This README was auto-generated from `inputschema.txt` and reformatted into a tidy template for review.

## Parameters (draft)

| name | type | required | default | description |
| --- | --- | ---: | --- | --- |
| startUrls | array | Required | — | Enter a valid Facebook page URL, e.g. https://www.facebook.com/humansofnewyork/. Note that you can only scrape public pages with this Actor, not personal profiles. |
| resultsLimit | integer | Optional | — | If this limit is not set, only the initial page of results will be extracted. |
| captionText | boolean | Optional | false | Extract video transcript (if available). |
| onlyPostsNewerThan | string | Optional | — | Scrape posts from the provided date to the present day (or date set in 'Older than'). The date should be in YYYY-MM-DD absolute format or in relative format, e.g., 1 day, 2 months, 3 years. The JSON input also supports adding time units (UTC timezone): Full or partial ISO timestamp (e.g., 2025-09-23T10:02:01) as absolute time and relative time, e.g., 1 hour or 2 minutes. |
| onlyPostsOlderThan | string | Optional | — | Scrape posts from the provided date to the past (or date set in 'Newer than'). The date should be in YYYY-MM-DD or full ISO absolute format or in relative format e.g. 1 days, 2 months, 3 years. The JSON input also supports adding time units (UTC timezone): Full or partial ISO timestamp (e.g., 2025-09-23T10:02:01) as absolute time and relative time, e.g., 1 hour or 2 minutes. "   --------example for apify/facebook-posts-scraper -------  "{   "startUrls": [     {       "url": "https://www.facebook.com/humansofnewyork/"     }   ],   "resultsLimit": 20,   "captionText": false }" |

> Note: Descriptions are pulled from free-form `inputschema.txt` and may need human proofreading. Types and defaults are best-effort extractions.

## Example input (draft)

```json
{
  "startUrls": [
    {
      "url": "https://www.facebook.com/humansofnewyork/"
    }
  ],
  "resultsLimit": 20,
  "captionText": false
}
```

---

If you want a different template (YAML frontmatter, different column order, more/less verbosity), tell me and I'll update the prototype and then reformat the rest of the actor READMEs.


## Examples

### Example 1 — generated

```json
{
  "startUrls": [
    {
      "url": "https://www.facebook.com/humansofnewyork/"
    }
  ],
  "resultsLimit": 20,
  "captionText": false
}
```

_Purpose: canonical or seed example._

### Example 2 — generated

```json
{
  "startUrls": [
    "https://example.com/"
  ]
}
```

_Purpose: auto-generated: minimal/edge/safe variant._

### Example 3 — generated

```json
{
  "startUrls": [
    "https://example.com/"
  ],
  "resultsLimit": 1,
  "captionText": false,
  "onlyPostsNewerThan": "example",
  "onlyPostsOlderThan": "example"
}
```

_Purpose: auto-generated: minimal/edge/safe variant._

### Example 4 — generated

```json
{
  "startUrls": [],
  "resultsLimit": 0,
  "captionText": false,
  "onlyPostsNewerThan": "example",
  "onlyPostsOlderThan": "example"
}
```

_Purpose: auto-generated: minimal/edge/safe variant._

### Example 5 — generated

```json
{
  "startUrls": [
    {
      "url": "https://www.facebook.com/humansofnewyork/"
    }
  ],
  "resultsLimit": 21,
  "captionText": false
}
```

_Purpose: auto-generated: minimal/edge/safe variant._


---

