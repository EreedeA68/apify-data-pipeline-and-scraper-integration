Scalable Apify Task RunnerThis framework provides a scalable and configurable way to run and manage Apify scraping jobs. Instead of hard-coding actor IDs and inputs, all tasks are defined in simple JSON files, allowing you to add, remove, or modify scraping jobs without touching the core Python code.How It Works: The 3-Step ProcessThe entire workflow is designed to be simple and repeatable:Configure: Define the specific arguments for your scraper (e.g., search terms, location) in a dedicated JSON file inside the inputs/ folder.Register: Link a human-readable name (like "Scrape Yelp for Restaurants") to your configuration file and an action (like "run a scraper") in the main tasks.json file.Execute: Run the task from your terminal using the name you just registered.Project Structure.
├── inputs/               # Directory for all scraper-specific argument files
│   ├── README.md         # Documentation on how to create input files
│   └── ... (your .json parameter files)
│
├── README.md             # This file: Project overview and setup
├── apify_client.py       # The "engine" - handles all communication with Apify
├── run_task.py           # The "entry point" - the script you run from the terminal
├── tasks.json            # The "task registry" - links names to actions and configs
└── actors.json           # A helpful reference list of available Apify actors
Setup InstructionsInstall Dependencies:pip install apify-client python-dotenv
Set Your API Token:Create a new file in this directory named .env and add your Apify API token to it:# .env file
APIFY_TOKEN="your_secret_api_token_here"
The script will automatically load this token.Step-by-Step Guide: Running a New ScraperLet's walk through the process of adding and running a new job to scrape Yelp.Step 1: Find an ActorFirst, you need the Actor's ID. You can browse the Apify Store or use the provided actors.json file as a reference. For this example, we'll use the Yelp Scraper.From actors.json, we find the line:{ "name": "Yelp Scraper", "actor_id": "apify/yelp-scraper" }Our Actor ID is apify/yelp-scraper.Step 2: Create the Input FileNow, we define the arguments for this specific job.Create a new file in the inputs/ directory. Let's name it inputs/yelp_restaurants_phoenix.json.Go to the actor's page on Apify: https://apify.com/apify/yelp-scraperClick the "Input" tab and copy the JSON structure.Paste this structure into your new file and fill in the details. The final file should look like this:File: inputs/yelp_restaurants_phoenix.json{
  "actor_id": "apify/yelp-scraper",
  "run_input": {
    "searchTerms": ["restaurants"],
    "location": "Phoenix, AZ",
    "maxResults": 25
  },
  "output_format": "csv"
}
(For more details on creating these files, see inputs/README.md)Step 3: Register the New TaskNext, we give our job a friendly name in the main tasks.json file. Open tasks.json and add a new JSON object to the list:File: tasks.json[
  // ... other tasks can be here ...
  {
    "task_name": "Scrape Yelp for Phoenix Restaurants",
    "action": "run_actor_and_get_results",
    "params_file": "inputs/yelp_restaurants_phoenix.json"
  }
]
This tells the system that the task named "Scrape Yelp for Phoenix Restaurants" should run a scraper using the parameters we just defined.Step 4: Execute the TaskFinally, run the job from your terminal using the task_name you registered:python run_task.py "Scrape Yelp for Phoenix Restaurants"
The script will now start the Apify run. When it's finished, you will find the results saved in the output/ directory as a CSV file, because we specified "output_format": "csv" in our input file.
