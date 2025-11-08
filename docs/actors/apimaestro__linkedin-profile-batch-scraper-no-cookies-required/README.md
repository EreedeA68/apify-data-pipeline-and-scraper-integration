# apimaestro/linkedin-profile-batch-scraper-no-cookies-required

Scrapes multiple LinkedIn profiles in batch without requiring cookies.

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

### Example 1 — from catalog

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

### Example 2 — from catalog

```json
{
  "usernames": [
    "jeffweiner08",
    "linkedin.com/in/sheryl-sandberg",
    "https://www.linkedin.com/in/elon-musk"
  ],
  "includeEmail": true
}
```

### Example 3 — from catalog

```json
{
  "usernames": [
    "sundarpichai",
    "linkedin.com/in/susan-wojcicki",
    "https://www.linkedin.com/in/billgates"
  ],
  "includeEmail": false
}
```

### Example 4 — from catalog

```json
{
  "usernames": [
    "tim_cook",
    "https://www.linkedin.com/in/marybarra",
    "linkedin.com/in/markzuckerberg"
  ],
  "includeEmail": true
}
```

### Example 5 — from catalog

```json
{
  "usernames": [
    "shantanu_narayen",
    "linkedin.com/in/melindafrenchgates",
    "https://www.linkedin.com/in/larrypage"
  ],
  "includeEmail": false
}
```

