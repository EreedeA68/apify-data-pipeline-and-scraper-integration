# apify/instagram-scraper

This README was auto-generated from `inputschema.txt` and reformatted into a tidy template for review.

## Parameters (draft)

| name | type | required | default | description |
| --- | --- | ---: | --- | --- |
| "directUrls | array | Optional | — | Add one or more Instagram URLs to scrape. The field is optional, but you need to either use this field or search query below. |
| resultsType | Enum | Optional | posts | You can choose to get posts, comments or details from Instagram URLs. Comments can only be scraped from post URLs.  Value options: "posts": string "comments": string "details": string "mentions": string "stories": string |
| resultsLimit | integer | Optional | — | How many posts or comments (max 50 comments per post) you want to scrape from each Instagram URL. If you set this to 1, you will get a single post from each page. |
| onlyPostsNewerThan | string | Optional | — | Limit how far back to the history the scraper should go. The date should be in YYYY-MM-DD or full ISO absolute format or in relative format e.g. 1 days, 2 months, 3 years. All time values are taken in UTC timezone |
| isUserTaggedFeedURL | boolean | Optional | — | Get the tagged posts for each profile |
| isUserReelFeedURL | boolean | Optional | — | Get the reels posts for each profile |
| search | string | Optional | — | Provide a search query which will be used to search Instagram for profiles, hashtags or places. |
| searchType | Enum | Optional | hashtag | What type of pages to search for (you can look for hashtags, profiles or places).  Value options: "user": string "hashtag": string "place": string |
| searchLimit | integer | Optional | — | How many search results (hashtags, users or places) should be returned. |
| enhanceUserSearchWithFacebookPage | boolean | Optional | — | For each user from the top 10, the scraper extracts their Facebook page that sometimes contains their business email. Please keep in mind that you are forbidden to collect personal data in certain jurisdictions. Please see this article for more details. |
| addParentData | boolean | Optional | false | Only for feed items - add data source to results, i.e. for profile posts metadata is profile, for tag posts metadata is hashtag  Default value of this property is false"  "directUrls": [     "https://www.instagram.com/humansofny/"   ],   "resultsType": "posts",   "resultsLimit": 200,   "searchType": "hashtag",   "searchLimit": 1,   "addParentData": false }" |

> Note: Descriptions are pulled from free-form `inputschema.txt` and may need human proofreading. Types and defaults are best-effort extractions.

## Example input (draft)

_No parsed example found in schema. Please add one._

---

If you want a different template (YAML frontmatter, different column order, more/less verbosity), tell me and I'll update the prototype and then reformat the rest of the actor READMEs.


## Examples

### Example 1 — generated

```json
{
  "\"directUrls": [
    "https://example.com/"
  ],
  "resultsType": "posts",
  "resultsLimit": 1,
  "onlyPostsNewerThan": "example",
  "isUserTaggedFeedURL": false,
  "isUserReelFeedURL": false,
  "search": "example",
  "searchType": "user",
  "searchLimit": 1,
  "enhanceUserSearchWithFacebookPage": false,
  "addParentData": false
}
```

_Purpose: canonical or seed example._

### Example 2 — generated

```json
{
  "\"directUrls": [],
  "resultsType": "posts",
  "resultsLimit": 0,
  "onlyPostsNewerThan": "example",
  "isUserTaggedFeedURL": false,
  "isUserReelFeedURL": false,
  "search": "example",
  "searchType": "user",
  "searchLimit": 0,
  "enhanceUserSearchWithFacebookPage": false,
  "addParentData": false
}
```

_Purpose: auto-generated: minimal/edge/safe variant._

### Example 3 — generated

```json
{
  "\"directUrls": [
    "https://example.com/"
  ],
  "resultsType": "posts",
  "resultsLimit": 2,
  "onlyPostsNewerThan": "example_test",
  "isUserTaggedFeedURL": false,
  "isUserReelFeedURL": false,
  "search": "example",
  "searchType": "user",
  "searchLimit": 2,
  "enhanceUserSearchWithFacebookPage": false,
  "addParentData": false
}
```

_Purpose: auto-generated: minimal/edge/safe variant._


---

