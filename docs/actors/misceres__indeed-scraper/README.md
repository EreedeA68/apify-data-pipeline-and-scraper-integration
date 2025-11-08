# misceres/indeed-scraper

Scrapes job listings from Indeed for multiple positions and locations.

## Parameters (draft)

| name | type | required | default | description |
| --- | --- | ---: | --- | --- |
| position | string | Optional | — | Any combination of positions or keywords for search. If Start URLs are used, search position is disabled. |
| country | Enum | Optional | US | Country for job search  Value options: "AQ": string "AR": string "AU": string "AT": string "BH": string "BE": string "BR": string "CA": string "CL": string "CN": string "CO": string "CR": string "CZ": string "DK": string "EC": string "EG": string "FI": string "FR": string "DE": string "GR": string "HK": string "HU": string "IN": string "ID": string "IE": string "IL": string "IT": string "JP": string "KW": string "LU": string "MX": string "MA": string "NL": string "NZ": string "NG": string "NO": string "OM": string "PK": string "PA": string "PE": string "PH": string "PL": string "PT": string "QA": string "RO": string "SA": string "SG": string "ZA": string "KR": string "ES": string "SE": string "CH": string "TW": string "TH": string "TR": string "UA": string "AE": string "GB": string "US": string "UY": string "VE": string "VN": string |
| location | string | Optional | — | Any combination of city, zip code or locality for search |
| maxItems | integer | Optional | — | Limit of detail/product pages to be scraped |
| parseCompanyDetails | boolean | Optional | false | If true, will also navigate to company page of each job posting, to scrape company info not available directly on job posting page |
| saveOnlyUniqueItems | boolean | Optional | true | if true, only unique items will be scraped |
| followApplyRedirects | boolean | Optional | false | if true, will follow redirects of Indeed's externalApplyLink and output the final one |
| startUrls | array | Optional | — | List of URLs that will be scraped or crawled. Can be main website URL, category/search URLs, company jobs URL (in the format of https://www.indeed.com/cmp/Google/jobs) or detail/product URLs. Using this disables search. |
| maxItemsPerSearch | integer | Optional | — | Limit of detail/product pages to be scraped per URL in startUrls input field."    -------------------- examples for misceres/indeed-scraper --------------   "{   "position": "web developer",   "country": "US",   "location": "San Francisco",   "maxItems": 50,   "parseCompanyDetails": false,   "saveOnlyUniqueItems": true,   "followApplyRedirects": false |
| position | string | Optional | — | Any combination of positions or keywords for search. If Start URLs are used, search position is disabled. |
| country | Enum | Optional | US | Country for job search  Value options: "AQ": string "AR": string "AU": string "AT": string "BH": string "BE": string "BR": string "CA": string "CL": string "CN": string "CO": string "CR": string "CZ": string "DK": string "EC": string "EG": string "FI": string "FR": string "DE": string "GR": string "HK": string "HU": string "IN": string "ID": string "IE": string "IL": string "IT": string "JP": string "KW": string "LU": string "MX": string "MA": string "NL": string "NZ": string "NG": string "NO": string "OM": string "PK": string "PA": string "PE": string "PH": string "PL": string "PT": string "QA": string "RO": string "SA": string "SG": string "ZA": string "KR": string "ES": string "SE": string "CH": string "TW": string "TH": string "TR": string "UA": string "AE": string "GB": string "US": string "UY": string "VE": string "VN": string |
| location | string | Optional | — | Any combination of city, zip code or locality for search |
| maxItems | integer | Optional | — | Limit of detail/product pages to be scraped |
| parseCompanyDetails | boolean | Optional | false | If true, will also navigate to company page of each job posting, to scrape company info not available directly on job posting page |
| saveOnlyUniqueItems | boolean | Optional | true | if true, only unique items will be scraped |
| followApplyRedirects | boolean | Optional | false | if true, will follow redirects of Indeed's externalApplyLink and output the final one |
| startUrls | array | Optional | — | List of URLs that will be scraped or crawled. Can be main website URL, category/search URLs, company jobs URL (in the format of https://www.indeed.com/cmp/Google/jobs) or detail/product URLs. Using this disables search. |
| maxItemsPerSearch | integer | Optional | — | Limit of detail/product pages to be scraped per URL in startUrls input field."   ------------ examples for misceres/indeed-scraper -----------------------   "{   "position": "web developer",   "country": "US",   "location": "San Francisco",   "maxItems": 50,   "parseCompanyDetails": false,   "saveOnlyUniqueItems": true,   "followApplyRedirects": false }" |

> Note: Descriptions are pulled from free-form `inputschema.txt` and may need human proofreading. Types and defaults are best-effort extractions.

## Example input (draft)

```json
{
  "position": "web developer",
  "country": "US",
  "location": "San Francisco",
  "maxItems": 50,
  "parseCompanyDetails": false,
  "saveOnlyUniqueItems": true,
  "followApplyRedirects": false
}
```

---

If you want a different template (YAML frontmatter, different column order, more/less verbosity), tell me and I'll update the prototype and then reformat the rest of the actor READMEs.


## Examples

### Example 1 — from catalog

```json
{
  "position": "Software Engineer",
  "country": "US",
  "location": "San Francisco, CA",
  "maxItems": 50,
  "parseCompanyDetails": true,
  "saveOnlyUniqueItems": true,
  "followApplyRedirects": false,
  "startUrls": []
}
```

### Example 2 — from catalog

```json
{
  "position": "Data Analyst",
  "country": "Canada",
  "location": "Toronto, ON",
  "maxItems": 30,
  "parseCompanyDetails": false,
  "saveOnlyUniqueItems": true,
  "followApplyRedirects": true,
  "startUrls": []
}
```

### Example 3 — from catalog

```json
{
  "position": "Marketing Manager",
  "country": "UK",
  "location": "London",
  "maxItems": 20,
  "parseCompanyDetails": true,
  "saveOnlyUniqueItems": false,
  "followApplyRedirects": false,
  "startUrls": []
}
```

### Example 4 — from catalog

```json
{
  "position": "Registered Nurse",
  "country": "Australia",
  "location": "Sydney",
  "maxItems": 40,
  "parseCompanyDetails": true,
  "saveOnlyUniqueItems": true,
  "followApplyRedirects": true,
  "startUrls": []
}
```

### Example 5 — from catalog

```json
{
  "position": "Project Manager",
  "country": "Germany",
  "location": "Berlin",
  "maxItems": 25,
  "parseCompanyDetails": false,
  "saveOnlyUniqueItems": false,
  "followApplyRedirects": false,
  "startUrls": []
}
```

