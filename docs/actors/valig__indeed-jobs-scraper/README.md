# valig/indeed-jobs-scraper

Extracts job postings from Indeed with details like title, company, and location.

## Parameters (draft)

| name | type | required | default | description |
| --- | --- | ---: | --- | --- |
| country | Enum | Optional | us | Value options: "ar": string "au": string "at": string "bh": string "be": string "br": string "ca": string "cl": string "cn": string "co": string "cr": string "cz": string "dk": string "ec": string "eg": string "fi": string "fr": string "de": string "gr": string "hk": string "hu": string "in": string "id": string "ie": string "il": string "it": string "jp": string "kw": string "lu": string "my": string "mx": string "ma": string "nl": string "nz": string "ng": string "no": string "om": string "pk": string "pa": string "pe": string "ph": string "pl": string "pt": string "qa": string "ro": string "sa": string "sg": string "za": string "kr": string "es": string "se": string "ch": string "tw": string "th": string "tr": string "ua": string "ae": string "uk": string "us": string "uy": string "ve": string "vn": string |
| title | string | Optional | — | Job title, keywords, or company |
| location | string | Optional | — | City, state, zip code, or "remote" |
| limit | integer | Optional | 100 | Maximum results count |
| datePosted | Enum | Optional | — | Value options: "1": string "3": string "7": string "14": string"   ---------------- examples for valig/indeed-jobs-scraper -------------------   "{   "country": "us",   "title": "Web developer",   "location": "New York",   "limit": 100,   "datePosted": "7" }" |

> Note: Descriptions are pulled from free-form `inputschema.txt` and may need human proofreading. Types and defaults are best-effort extractions.

## Example input (draft)

```json
{
  "country": "us",
  "title": "Web developer",
  "location": "New York",
  "limit": 100,
  "datePosted": "7"
}
```

---

If you want a different template (YAML frontmatter, different column order, more/less verbosity), tell me and I'll update the prototype and then reformat the rest of the actor READMEs.


## Examples

### Example 1 — from catalog

```json
{
  "country": "US",
  "title": "Frontend Developer",
  "location": "New York",
  "limit": 50,
  "datePosted": "7"
}
```

### Example 2 — from catalog

```json
{
  "country": "Canada",
  "title": "Data Scientist",
  "location": "Toronto",
  "limit": 15,
  "datePosted": "14"
}
```

### Example 3 — from catalog

```json
{
  "country": "UK",
  "title": "UX Designer",
  "location": "London",
  "limit": 20,
  "datePosted": "3"
}
```

### Example 4 — from catalog

```json
{
  "country": "Germany",
  "title": "Backend Developer",
  "location": "Berlin",
  "limit": 30,
  "datePosted": "10"
}
```

### Example 5 — from catalog

```json
{
  "country": "Australia",
  "title": "Product Manager",
  "location": "Sydney",
  "limit": 25,
  "datePosted": "7"
}
```

