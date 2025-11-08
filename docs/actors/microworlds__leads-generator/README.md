# microworlds/leads-generator

Generates business leads and contact information from various sources.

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

### Example 1 — from catalog

```json
{
  "max_result": 40,
  "email_status": [
    "verified"
  ],
  "contact_job_titles": [
    "CEO",
    "Founder"
  ],
  "company_locations_country": [
    "United States"
  ],
  "company_industry": [
    "Software"
  ],
  "keywords": [
    "SaaS",
    "cloud"
  ]
}
```

### Example 2 — from catalog

```json
{
  "max_result": 50,
  "email_status": [
    "unverified"
  ],
  "contact_job_titles": [
    "Marketing Manager"
  ],
  "company_locations_country": [
    "Canada"
  ],
  "company_industry": [
    "E-commerce"
  ],
  "keywords": [
    "retail",
    "online store"
  ]
}
```

### Example 3 — from catalog

```json
{
  "max_result": 35,
  "email_status": [
    "verified"
  ],
  "contact_job_titles": [
    "CTO",
    "Engineering Manager"
  ],
  "company_locations_country": [
    "United Kingdom"
  ],
  "company_industry": [
    "Fintech"
  ],
  "keywords": [
    "banking",
    "finance"
  ]
}
```

### Example 4 — from catalog

```json
{
  "max_result": 30,
  "email_status": [
    "verified"
  ],
  "contact_job_titles": [
    "HR Manager",
    "Recruiter"
  ],
  "company_locations_country": [
    "Germany"
  ],
  "company_industry": [
    "Manufacturing"
  ],
  "keywords": [
    "industrial",
    "factory"
  ]
}
```

### Example 5 — from catalog

```json
{
  "max_result": 20,
  "email_status": [
    "unverified"
  ],
  "contact_job_titles": [
    "Product Manager"
  ],
  "company_locations_country": [
    "Australia"
  ],
  "company_industry": [
    "Healthcare"
  ],
  "keywords": [
    "medical",
    "pharmaceutical"
  ]
}
```

