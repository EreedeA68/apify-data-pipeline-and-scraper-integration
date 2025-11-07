# compass/crawler-google-places

This README was auto-generated from `inputschema.txt` and reformatted into a tidy template for review.

## Parameters (draft)

| name | type | required | default | description |
| --- | --- | ---: | --- | --- |
| searchStringsArray | array | Optional | — | Type what you’d normally search for in the Google Maps search bar, like English breakfast or pet shelter. Aim for unique terms for faster processing. Using similar terms (e.g., bar vs. restaurant vs. cafe) may slightly increase your capture rate but is less efficient.  ⚠️ Heads up: Adding a location directly to the search, e.g., restaurant Pittsburgh, can limit you to a maximum of 120 results per search term due to Google Maps' scrolling limit. |
| locationQuery | string | Optional | — | Define location using free text. Simpler formats work best; e.g., use City + Country rather than City + Country + State. Verify with the OpenStreetMap webapp for visual validation of the exact area you want to cover.  ⚠️ Automatically defined City polygons may be smaller than expected (e.g., they don't include agglomeration areas). If you need to define the whole city area, head over to the 📡 Geolocation parameters* section instead to select Country, State, County, City, or Postal code. For an even more precise location definition (especially when using City name as a starting point), head over to 🛰 Custom search area section to create polygon shapes of the areas you want to scrape. Note that 📍 Location settings always take priority over 📡 Geolocation* (so use either section but not both at the same time). |
| maxCrawledPlacesPerSearch | integer | Optional | — | Number of results you expect to get per each Search term, Category or URL. The higher the number, the longer it will take. |
| language | Enum | Optional | en | Results details will show in this language.  Value options: "en": string "af": string "az": string "id": string "ms": string "bs": string "ca": string "cs": string "da": string "de": string "et": string "es": string |
| categoryFilterWords | array | Optional | — | You can limit the places that are scraped based on the Category filter; you can choose as many categories for one flat fee for the whole field. ⚠️ Using categories can sometimes lead to false negatives, as many places do not properly categorize themselves, and there are over 4,000 available categories which Google Maps has. Using categories might filter out places that you’d like to scrape. To avoid this problem, you must list all categories that you want to scrape, including synonyms, e.g., divorce lawyer, divorce attorney, divorce service, etc. See the detailed description. |
| searchMatching | Enum | Optional | all | Restrict what places are scraped based on matching their name with provided 🔍 Search term. E.g., all places that have chicken in their name vs. places called Kentucky Fried Chicken.  Value options: "all": string "only_includes": string "only_exact": string |
| placeMinimumStars | Enum | Optional | — | Scrape only places with a rating equal to or above the selected stars. Places without reviews will also be skipped. Keep in mind, filtering by reviews reduces the number of places found per credit spent, as many will be excluded.  Value options: "two": string "twoAndHalf": string "three": string "threeAndHalf": string "four": string "fourAndHalf": string |
| website | Enum | Optional | allPlaces | Use this to exclude places without a website, or vice versa. This option is turned off by default.  Value options: "allPlaces": string "withWebsite": string "withoutWebsite": string |
| skipClosedPlaces | boolean | Optional | false | Skip places that are marked as temporary or permanently closed. Ideal for focusing on currently open places. |
| scrapePlaceDetailPage | boolean | Optional | false | Scrape detail pages of each place the Actor finds. This will slow down the Actor since it needs to open another page for each place individually.  The fields available only when scrapePlaceDetailPage is enabled include: reviewsDistribution, imageCategories, popularTimes fields, openingHours, BusinessConfirmationText, peopleAlsoSearch, reviewsTags, updatesFromCustomers, questionsAndAnswers, tableReservationLinks, orderBy, ownerUpdates, and hotel fields.  This option needs to be enabled if you wish to use any of the options below. |
| scrapeTableReservationProvider | boolean | Optional | false | Scrape table reservation provider data like name, address, email or phone. This data is present only in restaurants that have blue "RESERVE A TABLE" button |
| includeWebResults | boolean | Optional | false | Extract the "Web results" section located at the bottom of every place listing. |
| scrapeDirectories | boolean | Optional | false | Some places (e.g. malls) can have multiple businesses located inside them. This option will scrape inside the "Directory" or "At this place" as per different categories (example here). Turn this toggle on to include those places in your results.  ⚠️ Note that that full place details needs to be scraped in order to scrape directories. |
| maxQuestions | integer | Optional | 0 | Set the number of questions per place you expect to scrape. If you fill in 0 or leave the field empty, only the first question and answer will be scraped. To extract all questions, type 999 into the field.  ⚠️ Note that some of the fields contain personal data. |
| scrapeContacts | boolean | Optional | false | Enrich Google Maps places with contact details extracted from the business website, including business emails and social media profiles (Meta, LinkedIn, X, etc). Price is charged per place at $2 per 1000 places that have a website.  We exclude contacts of big chains: mcdonalds, starbucks, dominos, pizzahut, burgerking, kfc, subway, wendys, dunkindonuts, tacobell. |
| maximumLeadsEnrichmentRecords | integer | Optional | 0 | Enrich your results with detailed contact and company information, including employee names, job titles, emails, phone numbers, LinkedIn profiles, and key company data like industry and number of employees.  This setting allows you to set the maximum number of leads records you want to scrape per each place found on the map (that has a website). By default, it's set to 0 which means that no leads information will be scraped.  ⚠️ Note that some of the fields contain personal data. GDPR protects personal data in the European Union and by other regulations around the world. You should not scrape personal data unless you have a legitimate reason to do so. If you're unsure whether your use case is legitimate, please consult an attorney.  We exclude leads of big chains as these are not related to the local places: mcdonalds, starbucks, dominos, pizzahut, burgerking, kfc, subway, wendys, dunkindonuts, tacobell.  ⚠️ Cost warning: This is a multiplier. Requesting 10 leads for 1,000 places will attempt to find 10,000 total leads. You are only charged for leads successfully found. |
| leadsEnrichmentDepartments | array | Optional | — | You can use this filter to include only specific departments (like Sales, Marketing, or C-Suite). Note: This will only work if the ⏩ Add-on: Extract business leads information - Maximum leads per place (maximumLeadsEnrichmentRecords) option is enabled. Please note that some job titles are sometimes miscategorized in the wrong departments. |
| maxReviews | integer | Optional | 0 | Set the number of reviews you expect to get per place.  Please be aware that the Add-on: additional place details scraped charge applies to each place you scrape for reviews, as the Actor must access the detail page first. All prices are determined by your subscription plan.  To extract all reviews, leave this field empty.  Each output place item can contain maximum 5,000 reviews so in case more reviews are extracted, a duplicate place is stored with the next 5,000 reviews and so on. ⚠️ Enabling this feature might slow the search down. |
| reviewsStartDate | string | Optional | — | Either absolute date (e.g. 2024-05-03) or relative date from now into the past (e.g. 8 days, 3 months). JSON input also supports adding time in both absolute (ISO standard, e.g. 2024-05-03T20:00:00) and relative (e.g. 3 hours) formats. Absolute time is always interpreted in the UTC timezone, not your local timezone - please convert accordingly. Supported relative date & time units: minutes, hours, days, weeks, months, years. |
| reviewsSort | Enum | Optional | newest | Define the order in which reviews should be sorted.  Value options: "newest": string "mostRelevant": string "highestRanking": string "lowestRanking": string |
| reviewsFilterString | string | Optional | — | If you enter keywords, only reviews containing those keywords will be scraped. Leave it blank to scrape all reviews. |
| reviewsOrigin | Enum | Optional | all | Select whether you want all reviews (from Google, Tripadvisor, etc.) or only reviews from Google  Value options: "all": string "google": string |
| scrapeReviewsPersonalData | boolean | Optional | true | This setting allows you to get personal data about the reviewer (their ID, name, URL, and photo URL) and about review (ID and URL).  ⚠️ Personal data is protected by the GDPR in the European Union and by other regulations around the world. You should not scrape personal data unless you have a legitimate reason to do so. If you're unsure whether your reason is legitimate, consult your lawyers. |
| maxImages | integer | Optional | — | Set the number of images per place you expect to scrape.  Please be aware that the Add-on: additional place details scraped charge applies to each place you scrape for images, as the Actor must access the detail page first. All prices are determined by your subscription plan. |
| scrapeImageAuthors | boolean | Optional | false | Include the author name for each image.  ⚠️ Enabling this toggle may slow down processing as it requires fetching information for each image individually. |
| countryCode | Enum | Optional | — | Set the country where the data extraction should be carried out, e.g., United States.  Value options: "us": string "af": string "al": string "dz": string "as": string "ad": string "ao": string "ai": string "aq": string "ag": string "ar": string "am": string "aw": string "au": string "at": string "az": string "bs": string "bh": string "bd": string "bb": string "by": string "be": string "bz": string "bj": string "bm": string "bt": string "bo": string "ba": string "bw": string "bv": string "br": string "io": string "bn": string "bg": string "bf": string "bi": string "kh": string "cm": string "ca": string "cv": string "ky": string "cf": string "td": string "cl": string "cn": string "cx": string "cc": string "co": string "km": string "cg": string "cd": string "ck": string "cr": string "ci": string "hr": string "cu": string "cy": string "cz": string "dk": string "dj": string "dm": string "do": string "ec": string "eg": string "sv": string |
| city | string | Optional | — | Enter the city where the data extraction should be carried out, e.g., Pittsburgh.  ⚠️ Do not include State or Country names here.  ⚠️ Automatic City polygons may be smaller than expected (e.g., they don't include agglomeration areas). If you need that, set up the location using Country, State, County, City, or Postal code. |
| state | string | Optional | — | Set a state where the data extraction should be carried out, e.g., Massachusetts (mainly for the US addresses). |
| county | string | Optional | — | Set the county where the data extraction should be carried out. |
| postalCode | string | Optional | — | Set the postal code of the area where the data extraction should be carried out, e.g., 10001. |
| customGeolocation | object | Optional | — | Use this field to define the exact search area if other search area parameters don't work for you. See readme or our guide for details. |
| startUrls | array | Optional | — | Max 300 results per search URL. Valid format for URLs contains google.com/maps/. This feature also supports uncommon URL formats such as: google.com?cid=***, goo.gl/maps, and custom place list URL. |
| placeIds | array | Optional | — | List of place IDs. You can add place IDs one by one or upload a list using the Bulk edit option. Place ID has format ChIJreV9aqYWdkgROM_boL6YbwA |
| allPlacesNoSearchAction | Enum | Optional | — | Extract all places visible on the map. Use the Override zoom level parameter to select the level of detail. Higher zoom will scrape more places but will take longer to finish. You can test what place pins are visible with a specific zoom by changing the 16z part of the Google Maps URL.  Value options: "all_places_no_search_ocr": string "all_places_no_search_mouse": string Default value of this property is ""  "    ------- examples for compass/crawler-google-places ----------   " {   "searchStringsArray": [     "restaurant"   ],   "locationQuery": "New York, USA",   "maxCrawledPlacesPerSearch": 50,   "language": "en",   "searchMatching": "all",   "placeMinimumStars": "",   "website": "allPlaces",   "skipClosedPlaces": false,   "scrapePlaceDetailPage": false,   "scrapeTableReservationProvider": false,   "includeWebResults": false,   "scrapeDirectories": false,   "maxQuestions": 0,   "scrapeContacts": false,   "maximumLeadsEnrichmentRecords": 0,   "maxReviews": 0,   "reviewsSort": "newest",   "reviewsFilterString": "",   "reviewsOrigin": "all",   "scrapeReviewsPersonalData": true,   "scrapeImageAuthors": false,   "allPlacesNoSearchAction": "" } " |

> Note: Descriptions are pulled from free-form `inputschema.txt` and may need human proofreading. Types and defaults are best-effort extractions.

## Example input (draft)

```json
{
  "searchStringsArray": [
    "restaurant"
  ],
  "locationQuery": "New York, USA",
  "maxCrawledPlacesPerSearch": 50,
  "language": "en",
  "searchMatching": "all",
  "placeMinimumStars": "",
  "website": "allPlaces",
  "skipClosedPlaces": false,
  "scrapePlaceDetailPage": false,
  "scrapeTableReservationProvider": false,
  "includeWebResults": false,
  "scrapeDirectories": false,
  "maxQuestions": 0,
  "scrapeContacts": false,
  "maximumLeadsEnrichmentRecords": 0,
  "maxReviews": 0,
  "reviewsSort": "newest",
  "reviewsFilterString": "",
  "reviewsOrigin": "all",
  "scrapeReviewsPersonalData": true,
  "scrapeImageAuthors": false,
  "allPlacesNoSearchAction": ""
}
```

---

If you want a different template (YAML frontmatter, different column order, more/less verbosity), tell me and I'll update the prototype and then reformat the rest of the actor READMEs.


## Examples

### Example 1 — generated

```json
{
  "searchStringsArray": [
    "restaurant"
  ],
  "locationQuery": "New York, USA",
  "maxCrawledPlacesPerSearch": 50,
  "language": "en",
  "searchMatching": "all",
  "placeMinimumStars": "",
  "website": "allPlaces",
  "skipClosedPlaces": false,
  "scrapePlaceDetailPage": false,
  "scrapeTableReservationProvider": false,
  "includeWebResults": false,
  "scrapeDirectories": false,
  "maxQuestions": 0,
  "scrapeContacts": false,
  "maximumLeadsEnrichmentRecords": 0,
  "maxReviews": 0,
  "reviewsSort": "newest",
  "reviewsFilterString": "",
  "reviewsOrigin": "all",
  "scrapeReviewsPersonalData": true,
  "scrapeImageAuthors": false,
  "allPlacesNoSearchAction": ""
}
```

_Purpose: canonical or seed example._

### Example 2 — generated

```json
{
  "searchStringsArray": [
    "example"
  ],
  "locationQuery": "example",
  "maxCrawledPlacesPerSearch": 1,
  "language": "en",
  "categoryFilterWords": [
    "example"
  ],
  "searchMatching": "all",
  "placeMinimumStars": "two",
  "website": "allPlaces",
  "skipClosedPlaces": false,
  "scrapePlaceDetailPage": false,
  "scrapeTableReservationProvider": false,
  "includeWebResults": false,
  "scrapeDirectories": false,
  "maxQuestions": 1,
  "scrapeContacts": false,
  "maximumLeadsEnrichmentRecords": 1,
  "leadsEnrichmentDepartments": [
    "example"
  ],
  "maxReviews": 1,
  "reviewsStartDate": "2025-01-01",
  "reviewsSort": "newest",
  "reviewsFilterString": "example",
  "reviewsOrigin": "all",
  "scrapeReviewsPersonalData": false,
  "maxImages": 1,
  "scrapeImageAuthors": false,
  "countryCode": "us",
  "city": "example",
  "state": "example",
  "county": "example",
  "postalCode": "example",
  "customGeolocation": {},
  "startUrls": [
    "https://example.com/"
  ],
  "placeIds": [
    "example"
  ],
  "allPlacesNoSearchAction": "all_places_no_search_ocr"
}
```

_Purpose: auto-generated: minimal/edge/safe variant._

### Example 3 — generated

```json
{
  "searchStringsArray": [],
  "locationQuery": "example",
  "maxCrawledPlacesPerSearch": 0,
  "language": "en",
  "categoryFilterWords": [],
  "searchMatching": "all",
  "placeMinimumStars": "two",
  "website": "allPlaces",
  "skipClosedPlaces": false,
  "scrapePlaceDetailPage": false,
  "scrapeTableReservationProvider": false,
  "includeWebResults": false,
  "scrapeDirectories": false,
  "maxQuestions": 0,
  "scrapeContacts": false,
  "maximumLeadsEnrichmentRecords": 0,
  "leadsEnrichmentDepartments": [],
  "maxReviews": 0,
  "reviewsStartDate": "2025-01-01",
  "reviewsSort": "newest",
  "reviewsFilterString": "example",
  "reviewsOrigin": "all",
  "scrapeReviewsPersonalData": false,
  "maxImages": 0,
  "scrapeImageAuthors": false,
  "countryCode": "us",
  "city": "example",
  "state": "example",
  "county": "example",
  "postalCode": "example",
  "customGeolocation": {},
  "startUrls": [],
  "placeIds": [],
  "allPlacesNoSearchAction": "all_places_no_search_ocr"
}
```

_Purpose: auto-generated: minimal/edge/safe variant._

### Example 4 — generated

```json
{
  "searchStringsArray": [
    "restaurant"
  ],
  "locationQuery": "New York, USA_test",
  "maxCrawledPlacesPerSearch": 51,
  "language": "en",
  "searchMatching": "all",
  "placeMinimumStars": "",
  "website": "allPlaces",
  "skipClosedPlaces": false,
  "scrapePlaceDetailPage": false,
  "scrapeTableReservationProvider": false,
  "includeWebResults": false,
  "scrapeDirectories": false,
  "maxQuestions": 1,
  "scrapeContacts": false,
  "maximumLeadsEnrichmentRecords": 1,
  "maxReviews": 1,
  "reviewsSort": "newest",
  "reviewsFilterString": "",
  "reviewsOrigin": "all",
  "scrapeReviewsPersonalData": true,
  "scrapeImageAuthors": false,
  "allPlacesNoSearchAction": ""
}
```

_Purpose: auto-generated: minimal/edge/safe variant._


---

