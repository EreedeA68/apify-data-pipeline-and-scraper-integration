# borderline/indeed-scraper

Scrapes job listings from Indeed for specified positions and locations.

## Parameters (draft)

| name | type | required | default | description |
| --- | --- | ---: | --- | --- |
| country | Enum | Optional | — | Select country (default is US based) Enhance accuracy by selecting the associated country (e.g., 'fr' for French jobs on fr.indeed.com). Data is drawn directly from country-specific indeed.com platforms, ensuring relevant outcomes for your location.  Value options: "ar": string "au": string "at": string "bh": string "be": string "br": string "ca": string "cl": string "cn": string "co": string "cz": string "dk": string "fi": string "fr": string "de": string "gr": string "hk": string "hu": string "in": string "id": string "ie": string "il": string "it": string "jp": string "kw": string "lu": string "my": string "mx": string "ma": string "nl": string "nz": string "no": string "om": string "pe": string "ph": string "pl": string "pt": string "qa": string "ro": string "ru": string "sa": string "sg": string "za": string "kr": string "es": string "se": string "ch": string "tw": string "tr": string "ua": string "ae": string "uk": string "us": string |
| query | string | Optional | — | Enter your query |
| location | string | Optional | — | Specify city, state, zip, or 'remote' positions. (For better accuracy, pair location with the relevant country. E.g., Paris, set country to 'France' for precise results.) |
| maxRows | integer | Optional | — | Enter max rows (listings) to get) |
| radius | Enum | Optional | — | Enter radius (km or miles depending on country)  Value options: "0": string "5": string "10": string "15": string "25": string "35": string |
| remote | Enum | Optional | — | Select if you want to get remote or hybrid work  Value options: |
| level | Enum | Optional | — | Select job level  Value options: "entry_level": string |
| sort | Enum | Optional | — | Select sort  Value options: |
| jobType | Enum | Optional | — | Select job type  Value options: "fulltime": string "parttime": string "contract": string "internship": string |
| fromDays | Enum | Optional | — | Number of days since a job was published  Value options: "1": string "3": string |
| postedBy | Enum | Optional | — | Select whether you wish to receive only job offers published by employers or recruitment agencies (leave blank for both).  Value options: |
| urls | array | Optional | — | List of URLs to start with |
| maxRowsPerUrl | integer | Optional | — | Maximum number of rows to extract per URL |
| enableUniqueJobs | boolean | Optional | — | Set this to true to keep only unique jobs (duplicates will be skipped). Set this to false to save all jobs until the maximum number of rows is reached or the last page is scraped."   ------------------- examples for borderline/indeed-scraper ---------------------   "{   "country": "us",   "query": "Analyst",   "location": "New York",   "maxRows": 10000,   "remote": "remote",   "level": "entry_level",   "sort": "relevance",   "jobType": "fulltime",   "fromDays": "14",   "postedBy": "employer",   "urls": [     "https://indeed.com/cmp/google",     "https://www.indeed.com/jobs?q=engineer&l=San+Francisco&sc=0kf%3Afcckey%28b1f359487c26ba41%29%3B"   ],   "maxRowsPerUrl": 100 }" |

> Note: Descriptions are pulled from free-form `inputschema.txt` and may need human proofreading. Types and defaults are best-effort extractions.

## Example input (draft)

```json
{
  "country": "us",
  "query": "Analyst",
  "location": "New York",
  "maxRows": 10000,
  "remote": "remote",
  "level": "entry_level",
  "sort": "relevance",
  "jobType": "fulltime",
  "fromDays": "14",
  "postedBy": "employer",
  "urls": [
    "https://indeed.com/cmp/google",
    "https://www.indeed.com/jobs?q=engineer&l=San+Francisco&sc=0kf%3Afcckey%28b1f359487c26ba41%29%3B"
  ],
  "maxRowsPerUrl": 100
}
```

---

If you want a different template (YAML frontmatter, different column order, more/less verbosity), tell me and I'll update the prototype and then reformat the rest of the actor READMEs.


## Examples

### Example 1 — from catalog

```json
{
  "country": "us",
  "query": "Data Scientist",
  "location": "New York, NY",
  "maxRows": 50,
  "remote": "remote",
  "level": "entry_level",
  "sort": "relevance",
  "jobType": "fulltime",
  "fromDays": "7",
  "postedBy": "employer",
  "urls": [
    "https://www.indeed.com/jobs?q=Data+Scientist&l=New+York"
  ],
  "maxRowsPerUrl": 50
}
```

### Example 2 — from catalog

```json
{
  "country": "us",
  "query": "Software Engineer",
  "location": "San Francisco, CA",
  "maxRows": 100,
  "remote": "onsite",
  "level": "mid_level",
  "sort": "date",
  "jobType": "fulltime",
  "fromDays": "14",
  "postedBy": "employer",
  "urls": [
    "https://www.indeed.com/jobs?q=Software+Engineer&l=San+Francisco"
  ],
  "maxRowsPerUrl": 100
}
```

### Example 3 — from catalog

```json
{
  "country": "uk",
  "query": "Project Manager",
  "location": "London",
  "maxRows": 25,
  "remote": "hybrid",
  "level": "senior_level",
  "sort": "relevance",
  "jobType": "contract",
  "fromDays": "30",
  "postedBy": "staffing_agency",
  "urls": [
    "https://www.indeed.co.uk/jobs?q=Project+Manager&l=London"
  ],
  "maxRowsPerUrl": 25
}
```

### Example 4 — from catalog

```json
{
  "country": "ca",
  "query": "Marketing Specialist",
  "location": "Toronto",
  "maxRows": 40,
  "remote": "remote",
  "level": "entry_level",
  "sort": "date",
  "jobType": "fulltime",
  "fromDays": "7",
  "postedBy": "employer",
  "urls": [
    "https://www.indeed.ca/jobs?q=Marketing+Specialist&l=Toronto"
  ],
  "maxRowsPerUrl": 40
}
```

### Example 5 — from catalog

```json
{
  "country": "au",
  "query": "UX Designer",
  "location": "Sydney",
  "maxRows": 30,
  "remote": "onsite",
  "level": "mid_level",
  "sort": "relevance",
  "jobType": "fulltime",
  "fromDays": "14",
  "postedBy": "employer",
  "urls": [
    "https://au.indeed.com/jobs?q=UX+Designer&l=Sydney"
  ],
  "maxRowsPerUrl": 30
}
```

