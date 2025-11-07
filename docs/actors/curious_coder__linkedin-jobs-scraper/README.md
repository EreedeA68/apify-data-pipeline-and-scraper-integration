# curious_coder/linkedin-jobs-scraper

This README was auto-generated from `inputschema.txt` and reformatted into a tidy template for review.

## Parameters (draft)

| name | type | required | default | description |
| --- | --- | ---: | --- | --- |
| urls | array | Required | — | Go to linkedin jobs search page on incognito window (to access public version), search with required filters and once you are done, copy the full URL from address bar and pass it here. You can pass multiple search URLs |
| scrapeCompany | boolean | Optional | true | This will require additional scraping requests for each job record and take longer to scrape |
| count | integer | Optional | — | Limit number of jobs scraped"   ------------ examples for curious_coder/linkedin-jobs-scraper --------------------   "{   "urls": [     "https://www.linkedin.com/jobs/search/?position=1&pageNum=0"   ],   "scrapeCompany": true,   "count": 100 }" |

> Note: Descriptions are pulled from free-form `inputschema.txt` and may need human proofreading. Types and defaults are best-effort extractions.

## Example input (draft)

```json
{
  "urls": [
    "https://www.linkedin.com/jobs/search/?position=1&pageNum=0"
  ],
  "scrapeCompany": true,
  "count": 100
}
```

---

If you want a different template (YAML frontmatter, different column order, more/less verbosity), tell me and I'll update the prototype and then reformat the rest of the actor READMEs.


## Examples

### Example 1 — generated

```json
{
  "urls": [
    "https://www.linkedin.com/jobs/search/?position=1&pageNum=0"
  ],
  "scrapeCompany": true,
  "count": 100
}
```

_Purpose: canonical or seed example._

### Example 2 — generated

```json
{
  "urls": [
    "https://example.com/"
  ]
}
```

_Purpose: auto-generated: minimal/edge/safe variant._

### Example 3 — generated

```json
{
  "urls": [
    "https://example.com/"
  ],
  "scrapeCompany": false,
  "count": 1
}
```

_Purpose: auto-generated: minimal/edge/safe variant._

### Example 4 — generated

```json
{
  "urls": [],
  "scrapeCompany": false,
  "count": 0
}
```

_Purpose: auto-generated: minimal/edge/safe variant._

### Example 5 — generated

```json
{
  "urls": [
    "https://www.linkedin.com/jobs/search/?position=1&pageNum=0"
  ],
  "scrapeCompany": true,
  "count": 101
}
```

_Purpose: auto-generated: minimal/edge/safe variant._


---

