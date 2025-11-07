# apimaestro/linkedin-jobs-scraper-api

This README was auto-generated from `inputschema.txt` and reformatted into a tidy template for review.

## Parameters (draft)

| name | type | required | default | description |
| --- | --- | ---: | --- | --- |
| keywords | string | Required | engineer | Search keywords for jobs |
| location | string | Required | United States | location (e.g.,United States) |
| page_number | integer | Optional | 1 | Page number for pagination (starts from 1) |
| remote | Enum | Optional | — | Filter by workplace type  Value options: "onsite": string |
| sort | Enum | Optional | — | Sort order for job listings  Value options: |
| date_posted | Enum | Optional | — | Show results on Past month/week/day  Value options: "month": string |
| experienceLevel | Enum | Optional | — | Filter by experience level  Value options: "internship": string "entry": string "associate": string "mid_senior": string |
| easy_apply | Enum | Optional | — | Show only LinkedIn Easy Apply jobs  Value options: |
| under_10_applicants | Enum | Optional | — | Show only jobs with less than 10 applicants  Value options: |
| limit | integer | Optional | 100 | Optional: Limit the number of results (1-100)  Default value of this property is 100"   ----------- examples for apimaestro/linkedin-jobs-scraper-api ------------------   "{   "keywords": "engineer",   "location": "United States",   "page_number": 1,   "limit": 100 }" |

> Note: Descriptions are pulled from free-form `inputschema.txt` and may need human proofreading. Types and defaults are best-effort extractions.

## Example input (draft)

```json
{
  "keywords": "engineer",
  "location": "United States",
  "page_number": 1,
  "limit": 100
}
```

---

If you want a different template (YAML frontmatter, different column order, more/less verbosity), tell me and I'll update the prototype and then reformat the rest of the actor READMEs.


## Examples

### Example 1 — generated

```json
{
  "keywords": "engineer",
  "location": "United States",
  "page_number": 1,
  "limit": 100
}
```

_Purpose: canonical or seed example._

### Example 2 — generated

```json
{
  "keywords": "example",
  "location": "example"
}
```

_Purpose: auto-generated: minimal/edge/safe variant._

### Example 3 — generated

```json
{
  "keywords": "example",
  "location": "example",
  "page_number": 1,
  "remote": "onsite",
  "sort": "relevant",
  "date_posted": "month",
  "experienceLevel": "internship",
  "easy_apply": "true",
  "under_10_applicants": "true",
  "limit": 1
}
```

_Purpose: auto-generated: minimal/edge/safe variant._

### Example 4 — generated

```json
{
  "keywords": "example",
  "location": "example",
  "page_number": 0,
  "remote": "onsite",
  "sort": "relevant",
  "date_posted": "month",
  "experienceLevel": "internship",
  "easy_apply": "true",
  "under_10_applicants": "true",
  "limit": 0
}
```

_Purpose: auto-generated: minimal/edge/safe variant._

### Example 5 — generated

```json
{
  "keywords": "engineer_test",
  "location": "United States",
  "page_number": 2,
  "limit": 101
}
```

_Purpose: auto-generated: minimal/edge/safe variant._


---

