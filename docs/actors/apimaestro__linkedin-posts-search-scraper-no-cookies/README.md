# apimaestro/linkedin-posts-search-scraper-no-cookies

Scrapes LinkedIn posts based on search queries without using cookies.


## Parameters (draft)

| name | type | required | default | description |
| --- | --- | ---: | --- | --- |
| keyword | string | Required | coding | Keyword or phrase to search for in LinkedIn posts. Use double quotes for exact match (e.g., "hiring" OR "growth") |
| sort_type | Enum | Optional | relevance | Sort results by relevance or date posted  Value options: "relevance": string "date_posted": string |
| page_number | integer | Optional | 1 | Page number for pagination |
| date_filter | Enum | Optional | — | Filter posts by date range  Value options: "past-24h": string "past-week": string "past-month": string |
| limit | integer | Optional | 50 | Optional: Limit the number of results per page (1-50) |
| company_urns | string | Optional | — | Filter posts by company URNs (comma-separated, e.g., '1441,1035'). If you don't know the company's urn, you can get from our company_details actor or from post search url |
| author_company_urns | string | Optional | — | Filter posts by authors from specific companies (comma-separated, e.g., '1035,1441'). If you don't know the company's urn, you can get from our company_details actor |
| author_industry_urns | string | Optional | — | Filter posts by authors from specific industries (comma-separated, e.g., '43,4'). Industry URNs can be found in url search page after authorIndustry= |
| author_job_title | string | Optional | — | Filter posts by authors with specific job titles (e.g., 'software engineer', 'data scientist', 'CEO') |
| member_urns | string | Optional | — | Filter posts by specific LinkedIn members (comma-separated member URNs, e.g., 'ACoAAA8BYqEBCGLg_vT_ca6mMEqkpp9nVffJ3hc,ACoAAAN_ns4B726S_9VIi12uNOrXqJcNVgcnd_Q'). Member URNs can be found in url search page after fromMember= |
| total_posts | integer | Optional | — | Enable automatic pagination: Set the total number of posts to scrape. This will override manual pagination settings."    -------------- examples for apimaestro/linkedin-posts-search-scraper-no-cookies ------------------  "{   "keyword": "coding",   "sort_type": "relevance",   "page_number": 1,   "date_filter": "",   "limit": 50 }" |

> Note: Descriptions are pulled from free-form `inputschema.txt` and may need human proofreading. Types and defaults are best-effort extractions.

## Example input (draft)

```json
{
  "keyword": "coding",
  "sort_type": "relevance",
  "page_number": 1,
  "date_filter": "",
  "limit": 50
}
```

---

If you want a different template (YAML frontmatter, different column order, more/less verbosity), tell me and I'll update the prototype and then reformat the rest of the actor READMEs.


## Examples

### Example 1 — from catalog

```json
{
  "keyword": "remote software engineer",
  "sort_type": "relevance",
  "page_number": 1,
  "date_filter": "past-week",
  "limit": 50
}
```

### Example 2 — from catalog

```json
{
  "keyword": "data science",
  "sort_type": "date_posted",
  "page_number": 2,
  "date_filter": "past-month",
  "limit": 30
}
```

### Example 3 — from catalog

```json
{
  "keyword": "product manager",
  "sort_type": "relevance",
  "page_number": 1,
  "date_filter": "past-24h",
  "limit": 40
}
```

### Example 4 — from catalog

```json
{
  "keyword": "ui/ux designer",
  "sort_type": "date_posted",
  "page_number": 3,
  "date_filter": "",
  "limit": 25
}
```

### Example 5 — from catalog

```json
{
  "keyword": "cloud engineer",
  "sort_type": "relevance",
  "page_number": 2,
  "date_filter": "past-week",
  "limit": 35
}
```

