# xmiso_scrapers/businesses-without-websites-leads-scraper-google-maps

This README was auto-generated from `inputschema.txt` and reformatted into a tidy template for review.

## Parameters (draft)

| name | type | required | default | description |
| --- | --- | ---: | --- | --- |
| business_type | Enum | Optional | — | Select type of business  Value options: "All": string "Restaurants & Food": string "Coffee & Tea Shops": string "Bars & Nightlife": string "Beauty & Personal Care": string "Fitness & Wellness": string "Shops & Stores": string "Health & Medical": string "Other Services": string "Real Estate & Housing": string "Auto Services": string "Education & Childcare": string |
| country | Enum | Optional | — | Select the country code  Value options: |
| last_updated | string | Optional | — | Retrieve only results published after this date (YYYY-MM-DD) |
| has_email | boolean | Optional | — | Filter only leads with email |
| max_results | integer | Optional | 100 | Maximum number of results to retrieve  Default value of this property is 100"    -------- examples for xmiso_scrapers/businesses-without-websites-leads-scraper-google-maps ----------   "{   "business_type": "All",   "country": "All",   "max_results": 100 }" |

> Note: Descriptions are pulled from free-form `inputschema.txt` and may need human proofreading. Types and defaults are best-effort extractions.

## Example input (draft)

```json
{
  "business_type": "All",
  "country": "All",
  "max_results": 100
}
```

---

If you want a different template (YAML frontmatter, different column order, more/less verbosity), tell me and I'll update the prototype and then reformat the rest of the actor READMEs.


## Examples

### Example 1 — generated

```json
{
  "business_type": "All",
  "country": "All",
  "max_results": 100
}
```

_Purpose: canonical or seed example._

### Example 2 — generated

```json
{
  "business_type": "All",
  "country": "All",
  "last_updated": "2025-01-01",
  "has_email": false,
  "max_results": 1
}
```

_Purpose: auto-generated: minimal/edge/safe variant._

### Example 3 — generated

```json
{
  "business_type": "All",
  "country": "All",
  "last_updated": "2025-01-01",
  "has_email": false,
  "max_results": 0
}
```

_Purpose: auto-generated: minimal/edge/safe variant._

### Example 4 — generated

```json
{
  "business_type": "All",
  "country": "All",
  "max_results": 101
}
```

_Purpose: auto-generated: minimal/edge/safe variant._


---

