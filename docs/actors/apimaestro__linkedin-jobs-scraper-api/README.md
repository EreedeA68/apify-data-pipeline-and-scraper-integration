# apimaestro/linkedin-jobs-scraper-api

Scrapes LinkedIn job postings and details using the API.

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

### Example 1 — from catalog

```json
{
  "keywords": "Software Engineer",
  "page_number": 1,
  "limit": 50,
  "remote": "onsite",
  "sort": "relevant",
  "date_posted": "past-week",
  "experienceLevel": "entry_level",
  "easy_apply": "false",
  "under_10_applicants": "false"
}
```

### Example 2 — from catalog

```json
{
  "keywords": "Data Scientist",
  "location": " United States",
  "page_number": 1,
  "limit": 30,
  "remote": "remote",
  "sort": "recent",
  "date_posted": "past-month",
  "experienceLevel": "mid_level",
  "easy_apply": "true",
  "under_10_applicants": "true"
}
```

### Example 3 — from catalog

```json
{
  "keywords": "Product Manager",
  "location": "United Kingdom",
  "page_number": 2,
  "limit": 20,
  "remote": "hybrid",
  "sort": "relevant",
  "date_posted": "past-week",
  "experienceLevel": "senior",
  "easy_apply": "true",
  "under_10_applicants": "false"
}
```

### Example 4 — from catalog

```json
{
  "keywords": "UX Designer",
  "location": "Germany",
  "page_number": 1,
  "limit": 40,
  "remote": "onsite",
  "sort": "recent",
  "date_posted": "past-month",
  "experienceLevel": "mid_level",
  "easy_apply": "false",
  "under_10_applicants": "true"
}
```

### Example 5 — from catalog

```json
{
  "keywords": "Marketing Specialist",
  "location": "Canada",
  "page_number": 3,
  "limit": 25,
  "remote": "hybrid",
  "sort": "relevant",
  "date_posted": "past-week",
  "experienceLevel": "entry_level",
  "easy_apply": "true",
  "under_10_applicants": "false"
}
```

