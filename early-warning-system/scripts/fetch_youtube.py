# scripts/fetch_youtube.py
import pandas as pd
import os
import re
from googleapiclient.discovery import build

API_KEY = "YOUR_YOUTUBE_API_KEY"

youtube = build("youtube", "v3", developerKey=API_KEY)


def extract_video_id(url: str) -> str:
    """Extract video ID from YouTube URL"""
    match = re.search(r"(?:v=|youtu\.be/)([a-zA-Z0-9_-]{11})", url)
    return match.group(1) if match else url  # fallback if already ID


def fetch_comments(video_url: str, max_comments=200):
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
