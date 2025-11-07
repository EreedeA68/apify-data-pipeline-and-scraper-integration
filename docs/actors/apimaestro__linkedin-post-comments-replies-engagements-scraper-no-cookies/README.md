# apimaestro/linkedin-post-comments-replies-engagements-scraper-no-cookies

This README was auto-generated from `inputschema.txt` and reformatted into a tidy template for review.

## Parameters (draft)

| name | type | required | default | description |
| --- | --- | ---: | --- | --- |
| postIds | array | Required | — | List of LinkedIn post identifiers. You can use any of these formats:  Numeric post IDs (e.g., '7289521182721093633') Activity URLs (e.g., 'https://www.linkedin.com/posts/satyanadella_mayo-clinic-accelerates-personalized-medicine-activity-7285003244957773826-TrmI') |
| page_number | integer | Optional | 1 | Page number for pagination (starts from 1) |
| sortOrder | Enum | Optional | most recent | How comments should be sorted  Value options: "most recent": string "most relevant": string |
| limit | integer | Optional | 100 | Optional: Limit the number of comments returned per post (1-100)  Default value of this property is 100"   -------- examples for apimaestro/linkedin-post-comments-replies-engagements-scraper-no-cookies ---------------  "{   "postIds": [     "7289521182721093633",     "https://www.linkedin.com/posts/satyanadella_big-day-for-microsoft-365-copilot-im-really-activity-7320867199693246465-BAA0/"   ],   "page_number": 1,   "sortOrder": "most recent",   "limit": 100 }" |

> Note: Descriptions are pulled from free-form `inputschema.txt` and may need human proofreading. Types and defaults are best-effort extractions.

## Example input (draft)

```json
{
  "postIds": [
    "7289521182721093633",
    "https://www.linkedin.com/posts/satyanadella_big-day-for-microsoft-365-copilot-im-really-activity-7320867199693246465-BAA0/"
  ],
  "page_number": 1,
  "sortOrder": "most recent",
  "limit": 100
}
```

---

If you want a different template (YAML frontmatter, different column order, more/less verbosity), tell me and I'll update the prototype and then reformat the rest of the actor READMEs.


## Examples

### Example 1 — generated

```json
{
  "postIds": [
    "7289521182721093633",
    "https://www.linkedin.com/posts/satyanadella_big-day-for-microsoft-365-copilot-im-really-activity-7320867199693246465-BAA0/"
  ],
  "page_number": 1,
  "sortOrder": "most recent",
  "limit": 100
}
```

_Purpose: canonical or seed example._

### Example 2 — generated

```json
{
  "postIds": []
}
```

_Purpose: auto-generated: minimal/edge/safe variant._

### Example 3 — generated

```json
{
  "postIds": [
    "example"
  ],
  "page_number": 1,
  "sortOrder": "most recent",
  "limit": 1
}
```

_Purpose: auto-generated: minimal/edge/safe variant._

### Example 4 — generated

```json
{
  "postIds": [],
  "page_number": 0,
  "sortOrder": "most recent",
  "limit": 0
}
```

_Purpose: auto-generated: minimal/edge/safe variant._

### Example 5 — generated

```json
{
  "postIds": [
    "7289521182721093633",
    "https://www.linkedin.com/posts/satyanadella_big-day-for-microsoft-365-copilot-im-really-activity-7320867199693246465-BAA0/"
  ],
  "page_number": 2,
  "sortOrder": "most recent",
  "limit": 101
}
```

_Purpose: auto-generated: minimal/edge/safe variant._


---

