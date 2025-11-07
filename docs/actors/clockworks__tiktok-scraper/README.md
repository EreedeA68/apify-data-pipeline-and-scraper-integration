# clockworks/tiktok-scraper

This README was auto-generated from `inputschema.txt` and reformatted into a tidy template for review.

## Parameters (draft)

| name | type | required | default | description |
| --- | --- | ---: | --- | --- |
| hashtags | array | Optional | — | Just add one or more TikTok hashtags and the scraper will collect data about videos containing this hashtag: likes, users, followers and more. |
| resultsPerPage | integer | Optional | 1 | Add the number of tiktoks you want to scrape per hashtag, profile, or search query. This field is applicable to #️⃣ Hashtags, 😎 Profiles, and 🔍 Search. |
| profiles | array | Optional | — | Add one or multiple TikTok usernames you want to scrape. You can enter the usernames one by one, or use the Bulk edit section to add a prepared list. |
| profileScrapeSections | array | Optional | ["videos"] | If a profile has reposted videos, you can scrape them by selecting 'Reposts' |
| profileSorting | Enum | Optional | latest | Select Latest to scrape the most recent videos first, Oldest - the oldest videos first, Popular - the most popular videos first. Date filters only work with Latest and Oldest. Only supported for Videos section  Value options: "latest": string "popular": string "oldest": string |
| excludePinnedPosts | boolean | Optional | false | Tick to exclude pinned posts from profiles. Pinned posts are usually the first videos on a profile's page. |
| oldestPostDateUnified | string | Optional | — | Optional charged filter. Only videos uploaded after or on this date will be scraped. Alternatively, specify how old the scraped videos should be in days. Putting 1 will get you only today's posts, 2 - yesterday's and today's, and so on. |
| newestPostDate | string | Optional | — | Optional charged filter. Only videos uploaded before or on this date will be scraped. |
| mostDiggs | integer | Optional | — | Optional charged filter. Scrapes only videos with less hearts than the number you add. Doesn't work with date filters |
| leastDiggs | integer | Optional | — | Optional charged filter. Scrapes only videos with no less hearts than the number you add. Doesn't work with date filters |
| maxFollowersPerProfile | integer | Optional | — | Optional charged filter. Scrapes only profiles with less followers than the number you add. |
| maxFollowingPerProfile | integer | Optional | — | Optional charged filter. Scrapes only profiles with less following profiles than the number you add. |
| searchQueries | array | Optional | — | Your keyword will apply to both videos and profiles. Use the Search sorting field below to specify whether you want your search to apply to top content, videos or users. |
| searchSection | Enum | Optional | — | By default, this scraper will sort the search results by whatever shows up in the Top section of TikTok search. But you can narrow it down: if you want to apply your search query to just videos, use Video, just profiles - Profile.  Value options: "/video": string "/user": string |
| maxProfilesPerQuery | integer | Optional | 10 | Only applies to profile searches. In this case ignore the 💯 Number of videos section and choose the number of profiles you want to scrape here. |
| postURLs | array | Optional | — | Add the URLs of tiktok videos you want to scrape. You can paste video URLs one by one, or use the Bulk edit section to add a prepared list. |
| scrapeRelatedVideos | boolean | Optional | false | Tick to scrape related videos for the post URLs you provide.  The maximum number of scraped related videos is set by the resultsPerPage count. Note that this only works for direct video URLs from the postURLs field. |
| shouldDownloadVideos | boolean | Optional | false | This is a charged add-on. Tick to download TikTok videos. |
| shouldDownloadCovers | boolean | Optional | false | Tick to download TikTok video cover images (thumbnails). Note that this will increase time and costs needed to extract the data. |
| shouldDownloadSubtitles | boolean | Optional | false | Tick to download TikTok video subtitles (only when present on the video). Note that this will increase time and costs needed to extract the data. |
| shouldDownloadSlideshowImages | boolean | Optional | false | Tick to download TikTok slideshow images. Note that this will increase costs and time required for scraping. |
| shouldDownloadAvatars | boolean | Optional | false | Tick to download authors' profile pictures. Note that this will increase time and costs needed to extract the data. |
| shouldDownloadMusicCovers | boolean | Optional | false | Tick to download cover images of sounds used in posts. Note that this will increase time and costs needed to extract the data. |
| videoKvStoreIdOrName | string | Optional | — | Name (or ID) of the Key Value Store where the videos and other media like thumbnails will be stored. Omit to store in the default one. Using this option will provide a named Key-Value store can help bypass data retention and store the content forever until the store is manually deleted. |
| proxyCountryCode | Enum | Optional | None | Country to use with proxy. Use it in case you want to scrape posts only available for some country.  Value options: "None": string "AF": string "AL": string "DZ": string "AS": string "AD": string "AO": string "AI": string "AG": string "AR": string "AM": string "AU": string "AT": string "AZ": string "BS": string "BH": string "BD": string "BB": string "BY": string "BE": string "BZ": string "BJ": string "BM": string "BT": string "BO": string "BA": string "BW": string "BR": string "VG": string "BN": string "BG": string "BF": string "BI": string "KH": string "CM": string "CA": string "CV": string "KY": string "TD": string "CL": string "CO": string "CK": string "CR": string "HR": string "CY": string "CZ": string "CD": string "DK": string    Default value of this property is "None""   ------ example for clockworks/tiktok-scraper -----   "{   "hashtags": [     "fyp"   ],   "resultsPerPage": 100,   "profileScrapeSections": [     "videos"   ],   "profileSorting": "latest",   "excludePinnedPosts": false,   "searchSection": "",   "maxProfilesPerQuery": 10,   "scrapeRelatedVideos": false,   "shouldDownloadVideos": false,   "shouldDownloadCovers": false,   "shouldDownloadSubtitles": false,   "shouldDownloadSlideshowImages": false,   "shouldDownloadAvatars": false,   "shouldDownloadMusicCovers": false,   "proxyCountryCode": "None" }" |

> Note: Descriptions are pulled from free-form `inputschema.txt` and may need human proofreading. Types and defaults are best-effort extractions.

## Example input (draft)

```json
{
  "hashtags": [
    "fyp"
  ],
  "resultsPerPage": 100,
  "profileScrapeSections": [
    "videos"
  ],
  "profileSorting": "latest",
  "excludePinnedPosts": false,
  "searchSection": "",
  "maxProfilesPerQuery": 10,
  "scrapeRelatedVideos": false,
  "shouldDownloadVideos": false,
  "shouldDownloadCovers": false,
  "shouldDownloadSubtitles": false,
  "shouldDownloadSlideshowImages": false,
  "shouldDownloadAvatars": false,
  "shouldDownloadMusicCovers": false,
  "proxyCountryCode": "None"
}
```

---

If you want a different template (YAML frontmatter, different column order, more/less verbosity), tell me and I'll update the prototype and then reformat the rest of the actor READMEs.


## Examples

### Example 1 — generated

```json
{
  "hashtags": [
    "fyp"
  ],
  "resultsPerPage": 100,
  "profileScrapeSections": [
    "videos"
  ],
  "profileSorting": "latest",
  "excludePinnedPosts": false,
  "searchSection": "",
  "maxProfilesPerQuery": 10,
  "scrapeRelatedVideos": false,
  "shouldDownloadVideos": false,
  "shouldDownloadCovers": false,
  "shouldDownloadSubtitles": false,
  "shouldDownloadSlideshowImages": false,
  "shouldDownloadAvatars": false,
  "shouldDownloadMusicCovers": false,
  "proxyCountryCode": "None"
}
```

_Purpose: canonical or seed example._

### Example 2 — generated

```json
{
  "hashtags": [
    "fyp"
  ],
  "resultsPerPage": 1,
  "profiles": [
    "fyp"
  ],
  "profileScrapeSections": [
    "fyp"
  ],
  "profileSorting": "latest",
  "excludePinnedPosts": false,
  "oldestPostDateUnified": "2025-01-01",
  "newestPostDate": "2025-01-01",
  "mostDiggs": 1,
  "leastDiggs": 1,
  "maxFollowersPerProfile": 1,
  "maxFollowingPerProfile": 1,
  "searchQueries": [
    "example"
  ],
  "searchSection": "/video",
  "maxProfilesPerQuery": 1,
  "postURLs": [
    "https://example.com/"
  ],
  "scrapeRelatedVideos": false,
  "shouldDownloadVideos": false,
  "shouldDownloadCovers": false,
  "shouldDownloadSubtitles": false,
  "shouldDownloadSlideshowImages": false,
  "shouldDownloadAvatars": false,
  "shouldDownloadMusicCovers": false,
  "videoKvStoreIdOrName": "example",
  "proxyCountryCode": "None"
}
```

_Purpose: auto-generated: minimal/edge/safe variant._

### Example 3 — generated

```json
{
  "hashtags": [],
  "resultsPerPage": 0,
  "profiles": [],
  "profileScrapeSections": [],
  "profileSorting": "latest",
  "excludePinnedPosts": false,
  "oldestPostDateUnified": "2025-01-01",
  "newestPostDate": "2025-01-01",
  "mostDiggs": 0,
  "leastDiggs": 0,
  "maxFollowersPerProfile": 0,
  "maxFollowingPerProfile": 0,
  "searchQueries": [],
  "searchSection": "/video",
  "maxProfilesPerQuery": 0,
  "postURLs": [],
  "scrapeRelatedVideos": false,
  "shouldDownloadVideos": false,
  "shouldDownloadCovers": false,
  "shouldDownloadSubtitles": false,
  "shouldDownloadSlideshowImages": false,
  "shouldDownloadAvatars": false,
  "shouldDownloadMusicCovers": false,
  "videoKvStoreIdOrName": "example",
  "proxyCountryCode": "None"
}
```

_Purpose: auto-generated: minimal/edge/safe variant._

### Example 4 — generated

```json
{
  "hashtags": [
    "fyp"
  ],
  "resultsPerPage": 101,
  "profileScrapeSections": [
    "videos"
  ],
  "profileSorting": "latest",
  "excludePinnedPosts": false,
  "searchSection": "",
  "maxProfilesPerQuery": 11,
  "scrapeRelatedVideos": false,
  "shouldDownloadVideos": false,
  "shouldDownloadCovers": false,
  "shouldDownloadSubtitles": false,
  "shouldDownloadSlideshowImages": false,
  "shouldDownloadAvatars": false,
  "shouldDownloadMusicCovers": false,
  "proxyCountryCode": "None"
}
```

_Purpose: auto-generated: minimal/edge/safe variant._


---

