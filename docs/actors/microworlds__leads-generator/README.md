# microworlds/leads-generator

This README was auto-generated from `inputschema.txt` and reformatted into a tidy template for review.

## Parameters (draft)

| name | type | required | default | description |
| --- | --- | ---: | --- | --- |
| max_result | integer | Optional | — | Maximum number of results. Can pull up to 50k leads per run |
| contact_job_titles | array | Optional | — | Include any of these job titles. E.g., marketing, sales, manager, etc. |
| contact_job_not_titles | array | Optional | — | Exclude these job titles. E.g., marketing, sales, manager, etc. |
| contact_levels | array | Optional | — | Management Level |
| email_status | array | Optional | — | Email status of prospect |
| company_num_employees_range | array | Optional | — | Number of employees. E.g., 1-10, 201-500, etc |
| company_locations_country | array | Optional | — | Country of company's headquarters. E.g. United States, Germany, France, etc. |
| company_locations_city | array | Optional | — | City of company's headquarters (optional). E.g. New York, Dallas, Paris, etc. |
| company_not_locations_country | array | Optional | — | Country of company's headquarters is not here E.g. United States, Germany, France, etc. |
| company_not_locations_city | array | Optional | — | City of company's headquarters is not in these locations (optional). E.g. New York, Dallas, Paris, etc. |
| company_industry | array | Optional | — | Include any of these industries |
| keywords | array | Optional | — | Include these keywords. E.g. manufacturing, roofing, plumbing services |
| not_keywords | array | Optional | — | Exclude these keywords. E.g. manufacturing, roofing, plumbing services |
| contact_location_country | array | Optional | — | Country of prospects. E.g. United States, Germany, France, etc. |
| contact_location_city | array | Optional | — | City of prospects (optional). E.g. New York, Dallas, Paris, etc. |
| contact_not_location_country | array | Optional | — | Country of prospects are not here E.g. United States, Germany, France, etc. |
| contact_not_location_city | array | Optional | — | City of prospects are not here (optional). E.g. New York, Dallas, Paris, etc. |
| min_revenue | integer | Optional | — | Minimum revenue |
| max_revenue | integer | Optional | — | Maximum revenue"    --------------- examples for microworlds/leads-generator --------------------   "{   "max_result": 1000,   "email_status": [     "verified"   ] }" |

> Note: Descriptions are pulled from free-form `inputschema.txt` and may need human proofreading. Types and defaults are best-effort extractions.

## Example input (draft)

```json
{
  "max_result": 1000,
  "email_status": [
    "verified"
  ]
}
```

---

If you want a different template (YAML frontmatter, different column order, more/less verbosity), tell me and I'll update the prototype and then reformat the rest of the actor READMEs.


## Examples

### Example 1 — generated

```json
{
  "max_result": 1000,
  "email_status": [
    "verified"
  ]
}
```

_Purpose: canonical or seed example._

### Example 2 — generated

```json
{
  "max_result": 1,
  "contact_job_titles": [
    "example"
  ],
  "contact_job_not_titles": [
    "example"
  ],
  "contact_levels": [
    "example"
  ],
  "email_status": [
    "example"
  ],
  "company_num_employees_range": [
    "example"
  ],
  "company_locations_country": [
    "example"
  ],
  "company_locations_city": [
    "example"
  ],
  "company_not_locations_country": [
    "example"
  ],
  "company_not_locations_city": [
    "example"
  ],
  "company_industry": [
    "example"
  ],
  "keywords": [
    "example"
  ],
  "not_keywords": [
    "example"
  ],
  "contact_location_country": [
    "example"
  ],
  "contact_location_city": [
    "example"
  ],
  "contact_not_location_country": [
    "example"
  ],
  "contact_not_location_city": [
    "example"
  ],
  "min_revenue": 1,
  "max_revenue": 1
}
```

_Purpose: auto-generated: minimal/edge/safe variant._

### Example 3 — generated

```json
{
  "max_result": 0,
  "contact_job_titles": [],
  "contact_job_not_titles": [],
  "contact_levels": [],
  "email_status": [],
  "company_num_employees_range": [],
  "company_locations_country": [],
  "company_locations_city": [],
  "company_not_locations_country": [],
  "company_not_locations_city": [],
  "company_industry": [],
  "keywords": [],
  "not_keywords": [],
  "contact_location_country": [],
  "contact_location_city": [],
  "contact_not_location_country": [],
  "contact_not_location_city": [],
  "min_revenue": 0,
  "max_revenue": 0
}
```

_Purpose: auto-generated: minimal/edge/safe variant._

### Example 4 — generated

```json
{
  "max_result": 1001,
  "email_status": [
    "verified"
  ]
}
```

_Purpose: auto-generated: minimal/edge/safe variant._


---

