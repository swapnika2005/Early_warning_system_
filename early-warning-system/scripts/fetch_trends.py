# scripts/fetch_trends.py

import time
import pandas as pd
from pytrends.request import TrendReq
from pytrends.exceptions import TooManyRequestsError

# 🔹 Configure pytrends
pytrends = TrendReq(hl="en-US", tz=330)

# 🔹 Define search keywords (you can change/add more)
kw_list = ["hate speech", "ethnic violence", "misinformation"]

# 🔹 Retry logic for Google rate limits
def fetch_trends_with_retry(keywords, max_retries=5, wait_time=60):
    for attempt in range(max_retries):
        try:
            print(f"📊 Attempt {attempt + 1} — Fetching Google Trends data...")
            pytrends.build_payload(keywords, timeframe="now 7-d", geo="IN")  # IN = India
            data = pytrends.interest_over_time()

            if not data.empty:
                print("✅ Data successfully fetched from Google Trends.")
                return data.drop(columns=["isPartial"], errors="ignore")

            print("⚠️ No data returned. Retrying...")
        except TooManyRequestsError:
            wait = wait_time * (attempt + 2)
            print(f"⏳ Too many requests. Waiting {wait} seconds before retry...")
            time.sleep(wait)
        except Exception as e:
            print(f"❌ Unexpected error: {e}")
            break
    return pd.DataFrame()  # return empty dataframe if all retries fail


# 🔹 Fetch trends
data = fetch_trends_with_retry(kw_list)

# 🔹 Save or create fallback data
output_file = "data/google_trends.csv"

if not data.empty:
    data.to_csv(output_file)
    print(f"✅ Google Trends data saved to {output_file}")
else:
    print("⚠️ Google blocked the request or no data found.")
    print("📁 Creating dummy data so the dashboard can still run...")

    # Dummy fallback data
    fallback_data = {
        "date": pd.date_range(end=pd.Timestamp.today(), periods=7).strftime("%Y-%m-%d"),
        "hate speech": [45, 50, 65, 80, 70, 85, 60],
        "ethnic violence": [20, 25, 30, 40, 35, 45, 30],
        "misinformation": [55, 60, 75, 90, 85, 100, 70]
    }

    dummy_df = pd.DataFrame(fallback_data)
    dummy_df.to_csv(output_file, index=False)
    print(f"✅ Dummy trends data saved to {output_file} (for dashboard display).")
