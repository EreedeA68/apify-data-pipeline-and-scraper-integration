# valig/indeed-jobs-scraper

This README was auto-generated from `inputschema.txt` and reformatted into a tidy template for review.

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

### Example 1 — generated

```json
{
  "country": "us",
  "title": "Web developer",
  "location": "New York",
  "limit": 100,
  "datePosted": "7"
}
```

_Purpose: canonical or seed example._

### Example 2 — generated

```json
{
  "country": "ar",
  "title": "example",
  "location": "example",
  "limit": 1,
  "datePosted": "1"
}
```

_Purpose: auto-generated: minimal/edge/safe variant._

### Example 3 — generated

```json
{
  "country": "ar",
  "title": "example",
  "location": "example",
  "limit": 0,
  "datePosted": "1"
}
```

_Purpose: auto-generated: minimal/edge/safe variant._

### Example 4 — generated

```json
{
  "country": "us",
  "title": "Web developer_test",
  "location": "New York",
  "limit": 101,
  "datePosted": "7"
}
```

_Purpose: auto-generated: minimal/edge/safe variant._


---

