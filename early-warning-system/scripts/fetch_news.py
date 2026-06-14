import pandas as pd
import os
import requests
from datetime import datetime

# Make sure data folder exists
os.makedirs("data", exist_ok=True)

# Example: Fetch from NewsAPI (replace with your API key)
API_KEY = "1c147c5699f34765a6cc7ca290eedcbb"
QUERY = "early warning system"

url = f"https://newsapi.org/v2/everything?q={QUERY}&language=en&sortBy=publishedAt&apiKey={API_KEY}"
response = requests.get(url)

if response.status_code == 200:
    articles = response.json().get("articles", [])
    if articles:
        news_df = pd.DataFrame([
            {
                "title": a["title"],
                "source": a["source"]["name"],
                "publishedAt": a["publishedAt"],
                "url": a["url"]
            }
            for a in articles
        ])
        output_file = "data/news_articles.csv"
        news_df.to_csv(output_file, index=False)
        print(f"✅ News data saved to {output_file}")
    else:
        print("⚠️ No news articles found.")
else:
    print(f"❌ Failed to fetch news. Status code: {response.status_code}")
