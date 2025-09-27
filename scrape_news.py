from dotenv import load_dotenv
from firecrawl import Firecrawl
from pydantic import BaseModel
import json
import os
import time


class JsonSchema(BaseModel):
    title: str
    newsBody: str
    published_date: str
    published_time: str


firecrawl = Firecrawl(api_key=os.getenv('FIRECRAWL_API_KEY'))

with open('output.json', 'r') as file:
    data = json.load(file)

output_file = "scraped_news.json"


if os.path.exists(output_file):
    with open(output_file, "r") as f:
        existing_data = json.load(f)
else:
    existing_data = []

for item in data:
    try:
        result = firecrawl.scrape(
            f'{item["link"]}',
            formats=[{
                "type": "json",
                "schema": JsonSchema,
                "prompt": "Extract the title and the main content of the page in a JSON object with the following keys: title, newsBody, published_date, published_time. The value of newsBody should contain only the main content of the page without ads, navigation, or other unrelated content."
            }],
            only_main_content=False,
            timeout=120000
        )

        article = {
            "title": result.json.get("title"),
            "newsBody": result.json.get("newsBody"),
            "published_date": result.json.get("published_date"),
            "published_time": result.json.get("published_time"),
            "url": item["link"],
            "description": getattr(result.metadata, "description", None),
        }

        existing_data.append(article)

        with open(output_file, "w") as f:
            json.dump(existing_data, f, indent=4, ensure_ascii=False)

        print(f"✅ Saved: {article['title']}")
        time.sleep(2)

    except Exception as e:
        print(f"❌ Failed for {item['link']}: {e}")