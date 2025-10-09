Input Configuration for Apify TasksThis document explains how to create the JSON files in this inputs/ directory. Each file defines the parameters for a specific action called by the main run_task.py script. The structure of the JSON file must exactly match the arguments of the corresponding method in the apify_client.py class.1. How to Configure an Actor RunThis is the most common task. It applies to actions like run_actor_and_get_results. The JSON for this action requires two main keys: actor_id and run_input.actor_id (string): The unique identifier of the actor (e.g., apify/google-maps-scraper).run_input (object): This object is a direct copy-paste of the input schema from the actor's page on the Apify platform.output_format (string, optional): You can add this key to specify the output file type. Valid options are "json" (default) or "csv".Step-by-Step Guide to Create a run_inputLet's use the apify/google-maps-scraper as an example:Navigate to the Actor: Go to the actor's page on Apify: https://apify.com/apify/google-maps-scraperFind the Input Schema: Click on the "Input" tab. You will see a user interface for configuration, but below it, there is a JSON editor. This JSON structure is exactly what you need.Copy the JSON: Copy the entire content from that JSON editor. It might look like this:{
    "searchStringsArray": [],
    "city": "",
    "countryCode": "",
    "maxCrawledPlacesPerSearch": 100,
    "language": "en",
    "maxImages": 0,
    "maxReviews": 0,
    "proxyConfiguration": {
        "useApifyProxy": true
    }
}
Create Your Local Input File: Create a new file (e.g., inputs/my_gmaps_task.json).Assemble the Final JSON: In your new file, construct the final JSON object. Add the actor_id and nest the JSON you copied under the run_input key. Fill in the values you want for your specific run.Example (inputs/run_gmaps_task_params.json):{
  "actor_id": "apify/google-maps-scraper",
  "run_input": {
    "searchStringsArray": [
      "plumbers in phoenix arizona"
    ],
    "maxCrawledPlacesPerSearch": 20,
    "language": "en",
    "proxyConfiguration": {
      "useApifyProxy": true
    }
  }
}
2. How to Configure Other ActionsFor other actions, you simply provide the keys and values that match the method's arguments in apify_client.py.Action: get_last_run_resultsMethod Signature: get_last_run_results(self, actor_id: str, status: str, output_format: str)Required JSON Keys:actor_id (string): The actor you want to check.status (string): The status of the run you're looking for (e.g., SUCCEEDED, FAILED).output_format (string, optional): "json" or "csv".Example (inputs/get_last_gmaps_run_params.json):{
  "actor_id": "apify/google-maps-scraper",
  "status": "SUCCEEDED",
  "output_format": "csv"
}
Action: create_webhookMethod Signature: create_webhook(self, actor_id: str, event_types: list, request_url: str)Required JSON Keys:actor_id (string): The actor that will trigger the webhook.event_types (list of strings): A list of events to listen for (e.g., ["ACTOR.RUN.SUCCEEDED"]).request_url (string): The URL that Apify will send the POST request to.Example (inputs/create_webhook_task_params.json):{
  "actor_id": "apify/google-maps-scraper",
  "event_types": [
    "ACTOR.RUN.SUCCEEDED"
  ],
  "request_url": "[https://webhook.site/your-unique-url](https://webhook.site/your-unique-url)"
}

