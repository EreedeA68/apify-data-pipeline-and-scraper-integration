# apify/google-search-scraper

This README was auto-generated from `inputschema.txt` and reformatted into a tidy template for review.

## Parameters (draft)

| name | type | required | default | description |
| --- | --- | ---: | --- | --- |
| queries | string | Required | — | Use regular search words or enter Google Search URLs. You can also apply advanced Google search techniques, such as AI site:twitter.com or javascript OR python. You can also define selected search filters as separate fields below (in the Advanced search filters section). Just ensure that your queries do not exceed 32 words to comply with Google Search limits. |
| resultsPerPage | integer | Optional | — | Specifies the desired number of results per page that is passed to Google Search as the num parameter. However, Google applies its own internal filtering and quality checks, so the actual number of returned results may differ from this value, especially on the first page. To potentially retrieve more results closer to your desired count, consider enabling the "Unfiltered results" option from the "Additional settings" section below, which includes results that Google normally filters out. |
| maxPagesPerQuery | integer | Optional | — | Google AI Mode aiMode Enum Optional |
| aiMode | Enum | Optional | aiModeOff | Enable scraping of Google's AI Mode to perform Answer Engine Optimization (AEO), GEO targeting, track brand visibility, and analyze competitors.  This is a premium add-on available only to paying users.  Value options: "aiModeOff": string "aiModeWithSearchResults": string "aiModeOnly": string |
| maximumLeadsEnrichmentRecords | integer | Optional | 0 | Enrich your results with detailed contact and company information, including employee names, job titles, emails, phone numbers, LinkedIn profiles, and key company data like industry and number of employees.  This setting allows you to set the maximum number of leads records you want to scrape per each domain found. By default, it's set to 0 which means that no leads information will be scraped.  ⚠️ Note that some of the fields contain personal data. GDPR protects personal data in the European Union and by other regulations around the world. You should not scrape personal data unless you have a legitimate reason to do so. If you're unsure whether your use case is legitimate, please consult an attorney.  To keep your leads relevant, we automatically filter out large chains and online platforms (e.g., social media, retail giants, food delivery services).  ⚠️ Cost warning: This is a multiplier. Requesting 10 leads for 1,000 domains will attempt to find 10,000 total leads. You are only charged for leads successfully found. |
| leadsEnrichmentDepartments | array | Optional | — | You can use this filter to include only specific departments (like Sales, Marketing, or C-Suite). Note: This will only work if the ⏩ Add-on: Extract business leads information - Maximum leads per domain (maximumLeadsEnrichmentRecords) option is enabled. Please note that some job titles are sometimes miscategorized in the wrong departments. |
| focusOnPaidAds | boolean | Optional | false | Enable extraction of paid results (Google Ads). This feature improves ad detection accuracy by using an ad-specialized proxy to perform up to 3 retries for each search query. Best used for queries likely to show ads. An extra cost per search page applies when enabled, regardless of ads found. Pricing depends on your Apify subscription plan. |
| countryCode | Enum | Optional | — | Specifies the country used for the search and the Google Search domain (e.g. google.es for Spain). By default, the actor uses United States (google.com).  Value options: "af": string "al": string "dz": string "as": string "ad": string "ao": string "ai": string "aq": string "ag": string "ar": string "am": string "aw": string "au": string "at": string "az": string "bs": string "bh": string "bd": string "bb": string "by": string "be": string "bz": string "bj": string "bm": string "bt": string "bo": string "ba": string "bw": string "bv": string "br": string "io": string "bn": string "bg": string "bf": string "bi": string "kh": string "cm": string "ca": string "cv": string "ky": string "cf": string "td": string "cl": string "cn": string "cx": string "cc": string "co": string "km": string "cg": string "cd": string "ck": string "cr": string "ci": string "hr": string "cu": string "cy": string "cz": string "dk": string "dj": string "dm": string "do": string "ec": string "eg": string "sv": string "gq": string "er": string "ee": string "et": string "fk": string "fo": string "fj": string "fi": string "fr": string "gf": string "pf": string "tf": string "ga": string "gm": string "ge": string "de": string "gh": string "gi": string "gr": string "gl": string "gd": string "gp": string "gu": string "gt": string "gn": string "gw": string "gy": string "ht": string "hm": string "va": string "hn": string "hk": string "hu": string "is": string "in": string "id": string "ir": string "iq": string "ie": string "il": string "it": string "jm": string "jp": string "jo": string "kz": string "ke": string "ki": string "kp": string "kr": string "kw": string "kg": string "la": string "lv": string "lb": string "ls": string "lr": string "ly": string "li": string "lt": string "lu": string "mo": string "mk": string "mg": string "mw": string "my": string "mv": string "ml": string "mt": string "mh": string "mq": string "mr": string "mu": string "yt": string "mx": string "fm": string "md": string "mc": string "mn": string "ms": string "ma": string "mz": string "mm": string "na": string "nr": string "np": string "nl": string "an": string "nc": string "nz": string "ni": string "ne": string "ng": string "nu": string "nf": string "mp": string "no": string "om": string "pk": string "pw": string "ps": string "pa": string "pg": string "py": string "pe": string "ph": string "pn": string "pl": string "pt": string "pr": string "qa": string "re": string "ro": string "ru": string "rw": string "sh": string "kn": string "lc": string "pm": string "vc": string "ws": string "sm": string "st": string "sa": string "sn": string "cs": string "sc": string "sl": string "sg": string "sk": string "si": string "sb": string "so": string "za": string "gs": string "es": string "lk": string "sd": string "sr": string "sj": string "sz": string "se": string "ch": string "sy": string "tw": string "tj": string "tz": string "th": string "tl": string "tg": string "tk": string "to": string "tt": string "tn": string "tr": string "tm": string "tc": string "tv": string "ug": string "ua": string "ae": string "gb": string "us": string "um": string "uy": string "uz": string "vu": string "ve": string "vn": string "vg": string "vi": string "wf": string "eh": string "ye": string |
| searchLanguage | Enum | Optional | — | Restricts search results to pages in a specific language. For example, choosing 'German' results in pages only in German. Passed to Google Search as the lr URL query parameter. Read more here.  Value options: "ar": string "bg": string "ca": string "cs": string "da": string "de": string "el": string "en": string "es": string "et": string "fi": string "fr": string "hr": string "hu": string "id": string "is": string "it": string "iw": string "ja": string "ko": string "lt": string "lv": string "nl": string "no": string "pl": string "pt": string "ro": string "ru": string "sk": string "sl": string "sr": string "sv": string "tr": string "zh-CN": string "zh-TW": string |
| languageCode | Enum | Optional | — | Language of the Google Search interface (menus, buttons, etc. - not the search results themselves). Passed to Google Search as the hl URL query parameter. From Google Reference: You can use the hl request parameter to identify the language of your graphical interface. The hl parameter value may affect search results, especially on international queries when language restriction (using the lr parameter) is not explicitly specified. Read more here.  Value options: "af": string "sq": string "sm": string "ar": string "az": string "eu": string "be": string "bn": string "bh": string "bs": string "bg": string "ca": string "zh-CN": string "zh-TW": string "hr": string "cs": string "da": string "nl": string "en": string "eo": string "et": string "fo": string "fi": string "fr": string "fy": string "gl": string "ka": string "de": string "el": string "gu": string "iw": string "hi": string "hu": string "is": string "id": string "ia": string "ga": string "it": string "ja": string "jw": string "kn": string "ko": string "la": string "lv": string "lt": string "mk": string "ms": string "ml": string "mt": string "mr": string "ne": string "no": string "nn": string "oc": string "fa": string "pl": string "pt-BR": string "pt-PT": string "pa": string "ro": string "ru": string "gd": string "sr": string "si": string "sk": string "sl": string "es": string "su": string "sw": string "sv": string "tl": string "ta": string "te": string "th": string "ti": string "tr": string "uk": string "ur": string "uz": string "vi": string "cy": string "xh": string "zu": string |
| locationUule | string | Optional | — | The code for the exact location for the Google search. It's passed to Google Search as the uule URL query parameter. You can use the UULE code generator. Learn more about emulating local search. |
| forceExactMatch | boolean | Optional | false | If checked, the scraper will search for the exact phrase in the query. This is done by wrapping the query in quotes. Note that this may return fewer results. Also note that if you're using operators such as OR or AND, the whole query will be wrapped in quotes, such as "Windows AND macOS". If you want to search for queries such as "Windows" AND "macOS", you need to specify them directly in the queries field. |
| site | string | Optional | — | Limits the search to a specific site, such as: site:example.com. Note that the site filter takes precedence over the relatedToSite filter. If both filters are set, the relatedToSite filter will be ignored and not added to the search queries. |
| relatedToSite | string | Optional | — | Filters pages related to a specific site, such as: related:example.com. Note that the site filter takes precedence over the relatedToSite filter. If both filters are set, the relatedToSite filter will be ignored and not added to the search queries. |
| wordsInTitle | array | Optional | [] | Filters pages with specific words in the title. The scraper uses the intitle: operator, even for multiple words (e.g. recipe site:allrecipes.com intitle:"easy apple" intitle:pie). There's also a allintitle: operator available, but it's problematic when combined with other search filters, so the scraper avoids using it. If you need to use the allintitle: operator specifically, you can include it in your custom queries from the queries field. |
| wordsInText | array | Optional | [] | Filters pages with specific words in the text. The scraper uses the intext: operator, even for multiple words (e.g. cartoon site:wikipedia.com intext:cat intext:mouse). There's also a allintext: operator available, but it's problematic when combined with other search filters, so the scraper avoids using it. If you need to use the allintext: operator specifically, you can include it in your custom queries from the queries field. |
| wordsInUrl | array | Optional | [] | Filters pages with specific words in the URL. The scraper uses the inurl: operator, even for multiple words (e.g. recipe site:allrecipes.com inurl:apple inurl:pie). There's also a allinurl: operator available, but it's problematic when combined with other search filters, so the scraper avoids using it. If you need to use the allinurl: operator specifically, you can include it in your custom queries from the queries field. |
| quickDateRange | string | Optional | — | Filters results from a specific date range. d[number] specifies the number of past days (e.g. the past 10 days can be written as d10). The same applies to hours, weeks, months, and years: h[number], w[number], m[number], y[number]. Example for the past year: 'y1' or even 'y'. The value is passed to Google Search using the tbs URL query parameter, prefixed with qdr:. You should avoid combining this filter with the beforeDate and afterDate filters to prevent conflicts. |
| beforeDate | string | Optional | — | Filters results from before the specified date. Either absolute date (e.g. 2024-05-03) or relative date from now into the past (e.g. 8 days, 3 months). Absolute time is always interpreted in the UTC timezone, not your local timezone - please convert accordingly. Supported relative date & time units: days, weeks, months, years. You should avoid combining this filter with the quickDateRange filter to prevent conflicts. |
| afterDate | string | Optional | — | Filters results from after the specified date. Either absolute date (e.g. 2024-05-03) or relative date from now into the past (e.g. 8 days, 3 months). Absolute time is always interpreted in the UTC timezone, not your local timezone - please convert accordingly. Supported relative date & time units: days, weeks, months, years. You should avoid combining this filter with the quickDateRange filter to prevent conflicts. |
| fileTypes | array | Optional | — | Filters results of specific file types using the filetype: operator, such as filetype:pdf. You can select multiple file types as well. They will be combined with the OR operator, for example: filetype:doc OR filetype:txt. If you need to use a file type that is not in the list (such as a source code file type), you can include it in your custom queries from the queries field, using the filetype: operator. |
| mobileResults | boolean | Optional | false | If checked the scraper will return results for mobile version of Google search. Otherwise desktop results are returned. |
| includeUnfilteredResults | boolean | Optional | false | If checked the lower quality results that Google normally filters out will be included. |
| saveHtml | boolean | Optional | false | If checked the HTML of the Google Search results pages will be stored to the default dataset, under the html property. This is useful if you need to process the HTML, but it makes the dataset large. |
| saveHtmlToKeyValueStore | boolean | Optional | true | If checked the HTML of the Google Search results pages will be stored to the default key-value store and links to the files stored to the dataset under the htmlSnapshotUrl property. This is useful for debugging since you can easily view the pages in the browser. However, the use of this feature may slow down the Actor. |
| includeIcons | boolean | Optional | false | If checked all of the results (organicResults, paidResults, suggestedResults) will contain Base64-encoded icon image data if found.  Default value of this property is false"   ---------- examples for apify/google-search-scraper -------------   "{   "queries": "javascript\ntypescript\npython",   "resultsPerPage": 100,   "maxPagesPerQuery": 1,   "aiMode": "aiModeOff",   "maximumLeadsEnrichmentRecords": 0,   "focusOnPaidAds": false,   "searchLanguage": "",   "languageCode": "",   "forceExactMatch": false,   "wordsInTitle": [],   "wordsInText": [],   "wordsInUrl": [],   "mobileResults": false,   "includeUnfilteredResults": false,   "saveHtml": false,   "saveHtmlToKeyValueStore": true,   "includeIcons": false }" |

> Note: Descriptions are pulled from free-form `inputschema.txt` and may need human proofreading. Types and defaults are best-effort extractions.

## Example input (draft)

```json
{
  "queries": "javascript\ntypescript\npython",
  "resultsPerPage": 100,
  "maxPagesPerQuery": 1,
  "aiMode": "aiModeOff",
  "maximumLeadsEnrichmentRecords": 0,
  "focusOnPaidAds": false,
  "searchLanguage": "",
  "languageCode": "",
  "forceExactMatch": false,
  "wordsInTitle": [],
  "wordsInText": [],
  "wordsInUrl": [],
  "mobileResults": false,
  "includeUnfilteredResults": false,
  "saveHtml": false,
  "saveHtmlToKeyValueStore": true,
  "includeIcons": false
}
```

---

If you want a different template (YAML frontmatter, different column order, more/less verbosity), tell me and I'll update the prototype and then reformat the rest of the actor READMEs.


## Examples

### Example 1 — generated

```json
{
  "queries": "javascript\ntypescript\npython",
  "resultsPerPage": 100,
  "maxPagesPerQuery": 1,
  "aiMode": "aiModeOff",
  "maximumLeadsEnrichmentRecords": 0,
  "focusOnPaidAds": false,
  "searchLanguage": "",
  "languageCode": "",
  "forceExactMatch": false,
  "wordsInTitle": [],
  "wordsInText": [],
  "wordsInUrl": [],
  "mobileResults": false,
  "includeUnfilteredResults": false,
  "saveHtml": false,
  "saveHtmlToKeyValueStore": true,
  "includeIcons": false
}
```

_Purpose: canonical or seed example._

### Example 2 — generated

```json
{
  "queries": "example"
}
```

_Purpose: auto-generated: minimal/edge/safe variant._

### Example 3 — generated

```json
{
  "queries": "example",
  "resultsPerPage": 1,
  "maxPagesPerQuery": 1,
  "aiMode": "aiModeOff",
  "maximumLeadsEnrichmentRecords": 1,
  "leadsEnrichmentDepartments": [
    "example"
  ],
  "focusOnPaidAds": false,
  "countryCode": "af",
  "searchLanguage": "ar",
  "languageCode": "af",
  "locationUule": "example",
  "forceExactMatch": false,
  "site": "example",
  "relatedToSite": "example",
  "wordsInTitle": [
    "example"
  ],
  "wordsInText": [
    "example"
  ],
  "wordsInUrl": [
    "https://example.com/"
  ],
  "quickDateRange": "2025-01-01",
  "beforeDate": "2025-01-01",
  "afterDate": "2025-01-01",
  "fileTypes": [
    "example"
  ],
  "mobileResults": false,
  "includeUnfilteredResults": false,
  "saveHtml": false,
  "saveHtmlToKeyValueStore": false,
  "includeIcons": false
}
```

_Purpose: auto-generated: minimal/edge/safe variant._

### Example 4 — generated

```json
{
  "queries": "example",
  "resultsPerPage": 0,
  "maxPagesPerQuery": 0,
  "aiMode": "aiModeOff",
  "maximumLeadsEnrichmentRecords": 0,
  "leadsEnrichmentDepartments": [],
  "focusOnPaidAds": false,
  "countryCode": "af",
  "searchLanguage": "ar",
  "languageCode": "af",
  "locationUule": "example",
  "forceExactMatch": false,
  "site": "example",
  "relatedToSite": "example",
  "wordsInTitle": [],
  "wordsInText": [],
  "wordsInUrl": [],
  "quickDateRange": "2025-01-01",
  "beforeDate": "2025-01-01",
  "afterDate": "2025-01-01",
  "fileTypes": [],
  "mobileResults": false,
  "includeUnfilteredResults": false,
  "saveHtml": false,
  "saveHtmlToKeyValueStore": false,
  "includeIcons": false
}
```

_Purpose: auto-generated: minimal/edge/safe variant._

### Example 5 — generated

```json
{
  "queries": "javascript\ntypescript\npython_test",
  "resultsPerPage": 101,
  "maxPagesPerQuery": 2,
  "aiMode": "aiModeOff",
  "maximumLeadsEnrichmentRecords": 1,
  "focusOnPaidAds": false,
  "searchLanguage": "",
  "languageCode": "",
  "forceExactMatch": false,
  "wordsInTitle": [],
  "wordsInText": [],
  "wordsInUrl": [],
  "mobileResults": false,
  "includeUnfilteredResults": false,
  "saveHtml": false,
  "saveHtmlToKeyValueStore": true,
  "includeIcons": false
}
```

_Purpose: auto-generated: minimal/edge/safe variant._


---

