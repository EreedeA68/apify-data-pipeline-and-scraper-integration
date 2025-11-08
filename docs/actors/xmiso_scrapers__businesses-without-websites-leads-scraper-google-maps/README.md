# xmiso_scrapers/businesses-without-websites-leads-scraper-google-maps

Collects basic info of local businesses from Google Maps that don’t have websites.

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

### Example 1 — from catalog

```json
{
  "business_type": "Restaurant",
  "country": "US",
  "max_results": 50
}
```

### Example 2 — from catalog

```json
{
  "business_type": "Coffee Shop",
  "country": "CA",
  "max_results": 30
}
```

### Example 3 — from catalog

```json
{
  "business_type": "Bookstore",
  "country": "UK",
  "max_results": 20
}
```

### Example 4 — from catalog

```json
{
  "business_type": "Gym",
  "country": "CA",
  "max_results": 25
}
```

### Example 5 — from catalog

```json
{
  "business_type": "Bakery",
  "country": "AU",
  "max_results": 15
}
```

