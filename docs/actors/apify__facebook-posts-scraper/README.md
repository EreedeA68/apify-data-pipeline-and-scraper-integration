# apify/facebook-posts-scraper

Scrapes public Facebook posts, including text, images, reactions, and comments from pages or hashtags.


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

### Example 1 — from catalog

```json
{
  "startUrls": [
    {
      "url": "https://www.facebook.com/natgeo/"
    }
  ],
  "resultsLimit": 10,
  "captionText": true,
  "onlyPostsNewerThan": "2025-01-01",
  "onlyPostsOlderThan": "2025-11-01"
}
```

### Example 2 — from catalog

```json
{
  "startUrls": [
    {
      "url": "https://www.facebook.com/techcrunch/"
    }
  ],
  "resultsLimit": 5,
  "captionText": false,
  "onlyPostsNewerThan": "2025-05-01",
  "onlyPostsOlderThan": "2025-10-01"
}
```

### Example 3 — from catalog

```json
{
  "startUrls": [
    {
      "url": "https://www.facebook.com/humansofnewyork/"
    }
  ],
  "resultsLimit": 15,
  "captionText": false
}
```

### Example 4 — from catalog

```json
{
  "startUrls": [
    {
      "url": "https://www.facebook.com/nasa/"
    }
  ],
  "resultsLimit": 8,
  "captionText": true,
  "onlyPostsNewerThan": "2025-02-01",
  "onlyPostsOlderThan": "2025-08-01"
}
```

### Example 5 — from catalog

```json
{
  "startUrls": [
    {
      "url": "https://www.facebook.com/pewdiepie/"
    }
  ],
  "resultsLimit": 12,
  "captionText": false
}
```

