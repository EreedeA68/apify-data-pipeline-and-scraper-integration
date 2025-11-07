# apimaestro/linkedin-profile-batch-scraper-no-cookies-required

This README was auto-generated from `inputschema.txt` and reformatted into a tidy template for review.

## Parameters (draft)

| name | type | required | default | description |
| --- | --- | ---: | --- | --- |
| usernames | array | Required | ["neal-mohan"] | List of LinkedIn profile identifiers. You can use either: -Usernames (e.g., 'neal-mohan') -profile URLs (e.g., 'https://www.linkedin.com/in/neal-mohan') |
| includeEmail | boolean | Optional | false | Whether to include email address in the profile data extraction if available  Default value of this property is false"   ------------- examples for apimaestro/linkedin-profile-batch-scraper-no-cookies-required --------------------   "{   "usernames": [     "satyanadella",     "https://www.linkedin.com/in/neal-mohan",     "linkedin.com/in/mangabeira"   ],   "includeEmail": false }" |

> Note: Descriptions are pulled from free-form `inputschema.txt` and may need human proofreading. Types and defaults are best-effort extractions.

## Example input (draft)

```json
{
  "usernames": [
    "satyanadella",
    "https://www.linkedin.com/in/neal-mohan",
    "linkedin.com/in/mangabeira"
  ],
  "includeEmail": false
}
```

---

If you want a different template (YAML frontmatter, different column order, more/less verbosity), tell me and I'll update the prototype and then reformat the rest of the actor READMEs.


## Examples

### Example 1 — generated

```json
{
  "usernames": [
    "satyanadella",
    "https://www.linkedin.com/in/neal-mohan",
    "linkedin.com/in/mangabeira"
  ],
  "includeEmail": false
}
```

_Purpose: canonical or seed example._

### Example 2 — generated

```json
{
  "usernames": []
}
```

_Purpose: auto-generated: minimal/edge/safe variant._

### Example 3 — generated

```json
{
  "usernames": [
    "example"
  ],
  "includeEmail": false
}
```

_Purpose: auto-generated: minimal/edge/safe variant._

### Example 4 — generated

```json
{
  "usernames": [],
  "includeEmail": false
}
```

_Purpose: auto-generated: minimal/edge/safe variant._


---

