# apimaestro/linkedin-post-comments-replies-engagements-scraper-no-cookies

Fetches LinkedIn post comments, replies, and engagement data without needing cookies.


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

### Example 1 — from catalog

```json
{
  "postIds": [
    "7289521182721093633",
    "https://www.linkedin.com/posts/satyanadella_big-day-for-microsoft-365-copilot-activity-7320867199693246465/"
  ],
  "page_number": 1,
  "sortOrder": "most recent",
  "limit": 50
}
```

### Example 2 — from catalog

```json
{
  "postIds": [
    "7320867199693246465",
    "https://www.linkedin.com/posts/jeffbezos_amazon-expansion-activity-7310456789123456789/"
  ],
  "page_number": 1,
  "sortOrder": "most relevant",
  "limit": 30
}
```

### Example 3 — from catalog

```json
{
  "postIds": [
    "7351234567890123456",
    "https://www.linkedin.com/posts/sundarpichai_google-ai-activity-7331122334455667788/"
  ],
  "page_number": 2,
  "sortOrder": "most recent",
  "limit": 40
}
```

### Example 4 — from catalog

```json
{
  "postIds": [
    "7367890123456789012",
    "https://www.linkedin.com/posts/melindagates_global-health-activity-7345566778899001122/"
  ],
  "page_number": 1,
  "sortOrder": "most relevant",
  "limit": 20
}
```

### Example 5 — from catalog

```json
{
  "postIds": [
    "7378901234567890123",
    "https://www.linkedin.com/posts/billgates_climate-change-activity-7356677889900112233/"
  ],
  "page_number": 3,
  "sortOrder": "most recent",
  "limit": 25
}
```

