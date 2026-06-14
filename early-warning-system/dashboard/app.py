import os
import re
import pandas as pd
import matplotlib.pyplot as plt
import streamlit as st
from textblob import TextBlob
from googleapiclient.discovery import build

# ===============================
# 🔑 SETUP
# ===============================
API_KEY = "AIzaSyBAc5nAeQMUtwBM0o-c5tK60qXK3COLlMo"  # <-- Replace with your YouTube API key
youtube = build("youtube", "v3", developerKey=API_KEY)

# Page Configuration
st.set_page_config(page_title="⚠️ Early Warning System", layout="wide")

# ===============================
# 🎨 CUSTOM STYLING
# ===============================
st.markdown("""
    <style>
    /* Background gradient */
    .stApp {
        background: linear-gradient(120deg, #e0f2fe, #ffffff, #f1f5f9);
        background-attachment: fixed;
        color: #0f172a;
    }

    /* Top banner */
    .top-banner {
        background-color: #1e3a8a;
        padding: 15px;
        border-radius: 8px;
        text-align: center;
        color: white;
        font-size: 26px;
        font-weight: 700;
        letter-spacing: 0.5px;
        box-shadow: 0 2px 8px rgba(0,0,0,0.2);
        margin-bottom: 20px;
    }

    /* Section titles */
    h3, h2, h4 {
        color: #1e40af;
        font-family: 'Segoe UI', sans-serif;
        margin-top: 30px;
    }

    /* Buttons */
    div[data-testid="stButton"] > button {
        background-color: #2563eb;
        color: white;
        border-radius: 10px;
        font-size: 16px;
        font-weight: 600;
        padding: 0.6rem 1.2rem;
        transition: 0.3s;
        border: none;
    }
    div[data-testid="stButton"] > button:hover {
        background-color: #0f172a;
        transform: scale(1.05);
        color: #e0f2fe;
    }

    /* Text input */
    div[data-testid="stTextInput"] > label {
        color: #1e40af;
        font-weight: 600;
    }
    div[data-testid="stTextInput"] input {
        border-radius: 8px;
        border: 1px solid #93c5fd;
        background-color: #ffffff;
    }

    /* Data table */
    .dataframe {
        border: 1px solid #dbeafe;
        border-radius: 8px;
        background: #f8fafc;
    }

    hr {
        border: none;
        height: 2px;
        background: linear-gradient(to right, #3b82f6, #93c5fd, #3b82f6);
        margin: 20px 0;
    }
    </style>
""", unsafe_allow_html=True)

# ===============================
# 🎯 HEADER BAR
# ===============================
st.markdown("""
<div class="top-banner">
    ⚠️ Early Warning System Dashboard
</div>
<h4 style='text-align:center;'>🤖 AI + Human-in-the-loop Analysis for Online Risk Detection</h4>
""", unsafe_allow_html=True)

# ===============================
# 🔹 Helper Functions
# ===============================
def extract_video_id(url: str) -> str:
    """Extract video ID from YouTube URL"""
    match = re.search(r"(?:v=|youtu\.be/)([a-zA-Z0-9_-]{11})", url)
    return match.group(1) if match else url

def fetch_comments(video_url: str, max_comments=200):
    """Fetch comments using YouTube API"""
    video_id = extract_video_id(video_url)
    comments = []

    request = youtube.commentThreads().list(
        part="snippet",
        videoId=video_id,
        textFormat="plainText",
        maxResults=100
    )
    response = request.execute()

    while response and len(comments) < max_comments:
        for item in response.get("items", []):
            comment = item["snippet"]["topLevelComment"]["snippet"]["textDisplay"]
            comments.append(comment)

        if "nextPageToken" in response:
            response = youtube.commentThreads().list(
                part="snippet",
                videoId=video_id,
                textFormat="plainText",
                maxResults=100,
                pageToken=response["nextPageToken"]
            ).execute()
        else:
            break

    df = pd.DataFrame(comments, columns=["Comment"])
    os.makedirs("data", exist_ok=True)
    df.to_csv("data/youtube_comments.csv", index=False)
    return df

def classify_toxicity(comment):
    toxic_words = ["stupid", "idiot", "hate", "kill", "fool", "terrorist", "nonsense"]
    text = str(comment).lower()
    return "toxic" if any(word in text for word in toxic_words) else "non-toxic"

def get_sentiment(comment):
    polarity = TextBlob(str(comment)).sentiment.polarity
    if polarity > 0:
        return "positive"
    elif polarity < 0:
        return "negative"
    else:
        return "neutral"

# ===============================
# 🎥 YouTube Section
# ===============================
st.markdown("### 🎬 YouTube Comments Monitoring")
video_url = st.text_input("Enter YouTube Video URL:")

if st.button("🎯 Fetch & Analyze Comments") and video_url:
    with st.spinner("Fetching comments..."):
        df = fetch_comments(video_url, max_comments=300)
        st.success(f"✅ Fetched {len(df)} comments from YouTube")

        # Run analysis
        df["label"] = df["Comment"].apply(classify_toxicity)
        df["Sentiment"] = df["Comment"].apply(get_sentiment)

        # Show data
        st.dataframe(df.head(20))

        # Sentiment Chart
        sentiment_counts = df["Sentiment"].value_counts()
        fig, ax = plt.subplots(figsize=(6, 4))
        sentiment_counts.plot(kind="bar", color=["#16a34a", "#dc2626", "#6b7280"], ax=ax)
        ax.set_title("YouTube Comments Sentiment", fontsize=14, color="#1e3a8a")
        ax.set_ylabel("Count")
        st.pyplot(fig)

st.markdown("<hr>", unsafe_allow_html=True)

# ===============================
# 📰 Google News Section
# ===============================
st.markdown("### 📰 Google News Monitoring")
if os.path.exists("data/news_articles.csv"):
    news_df = pd.read_csv("data/news_articles.csv")
    st.dataframe(news_df.head(10))
else:
    st.warning("⚠️ Run `fetch_news.py` first to generate news data.")

st.markdown("<hr>", unsafe_allow_html=True)

# ===============================
# 📈 Google Trends Section
# ===============================
st.markdown("### 📈 Google Search Trends")

if os.path.exists("data/google_trends.csv"):
    trends_df = pd.read_csv("data/google_trends.csv")
    st.markdown("#### 🔍 Search Interest Over Time")

    if "date" in trends_df.columns:
        trends_df["date"] = pd.to_datetime(trends_df["date"])
        trends_df.set_index("date", inplace=True)

    fig, ax = plt.subplots(figsize=(8, 4))
    for col in trends_df.columns:
        ax.plot(trends_df.index, trends_df[col], label=col, linewidth=2)

    ax.set_title("Google Trends (Past 7 Days)", fontsize=14, color="#1e3a8a")
    ax.set_xlabel("Date", fontsize=11)
    ax.set_ylabel("Search Interest", fontsize=11)
    ax.legend()
    ax.grid(True, linestyle="--", alpha=0.5)
    st.pyplot(fig)

    with st.expander("📄 View Raw Data"):
        st.dataframe(trends_df.tail(10))
else:
    st.warning("⚠️ Run `fetch_trends.py` first to generate trends data.")
