# curious_coder/linkedin-jobs-scraper

Scrapes LinkedIn to collect job postings and related details.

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

### Example 1 — from catalog

```json
{
  "urls": [
    "https://www.linkedin.com/jobs/search/?keywords=Software%20Engineer&location=New%20York%2C%20United%20States&position=1&pageNum=0"
  ],
  "scrapeCompany": true,
  "count": 15
}
```

### Example 2 — from catalog

```json
{
  "urls": [
    "https://www.linkedin.com/jobs/search/?keywords=Data%20Scientist&location=San%20Francisco%2C%20California&position=1&pageNum=0"
  ],
  "scrapeCompany": true,
  "count": 30
}
```

### Example 3 — from catalog

```json
{
  "urls": [
    "https://www.linkedin.com/jobs/search/?keywords=Product%20Manager&location=London%2C%20United%20Kingdom&position=1&pageNum=0"
  ],
  "scrapeCompany": false,
  "count": 25
}
```

### Example 4 — from catalog

```json
{
  "urls": [
    "https://www.linkedin.com/jobs/search/?keywords=UX%20Designer&location=Toronto%2C%20Canada&position=1&pageNum=0"
  ],
  "scrapeCompany": true,
  "count": 30
}
```

### Example 5 — from catalog

```json
{
  "urls": [
    "https://www.linkedin.com/jobs/search/?keywords=DevOps%20Engineer&location=Sydney%2C%20Australia&position=1&pageNum=0"
  ],
  "scrapeCompany": false,
  "count": 20
}
```

