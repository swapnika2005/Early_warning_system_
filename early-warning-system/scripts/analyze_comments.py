import pandas as pd
from textblob import TextBlob
import os

# Ensure output folder exists
os.makedirs("data", exist_ok=True)

# Load comments
try:
    df = pd.read_csv("data/youtube_comments.csv")
except FileNotFoundError:
    print("❌ youtube_comments.csv not found in /data. Please run fetch_youtube.py first.")
    exit()

if "Comment" not in df.columns:
    print("❌ No 'Comment' column found in youtube_comments.csv.")
    exit()

# 🔹 Simple toxicity classification
toxic_words = ["stupid", "idiot", "hate", "kill", "fool", "terrorist", "nonsense"]

def classify_toxicity(comment):
    text = str(comment).lower()
    return "toxic" if any(word in text for word in toxic_words) else "non-toxic"

df["label"] = df["Comment"].apply(classify_toxicity)

# 🔹 Sentiment analysis
def get_sentiment(comment):
    analysis = TextBlob(str(comment)).sentiment.polarity
    if analysis > 0:
        return "positive"
    elif analysis < 0:
        return "negative"
    else:
        return "neutral"

df["Sentiment"] = df["Comment"].apply(get_sentiment)

# 🔹 Save new file with toxicity + sentiment
output_file = "data/classified_comments_with_sentiment.csv"
df.to_csv(output_file, index=False)
print(f"✅ Analysis complete. Saved as {output_file}")
