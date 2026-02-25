from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
import os

app = FastAPI(
    title="YouTube Comment Sentiment Predictor",
    description="API to predict whether a YouTube comment has positive, negative, or neutral sentiment.",
    version="1.0.0"
)

from itertools import islice
from youtube_comment_downloader import *

# Initialize the VADER sentiment analyzer
analyzer = SentimentIntensityAnalyzer()
downloader = YoutubeCommentDownloader()

class CommentRequest(BaseModel):
    video_url: str

class AnalyzedComment(BaseModel):
    text: str
    sentiment: str
    confidence_scores: dict

class SentimentResponse(BaseModel):
    total_comments_analyzed: int
    positive_count: int
    negative_count: int
    neutral_count: int
    overall_sentiment: str
    comments: list[AnalyzedComment]

@app.get("/", response_class=HTMLResponse)
def read_root():
    # Serve the frontend index.html file
    index_path = os.path.join(os.path.dirname(__file__), "index.html")
    try:
        with open(index_path, "r", encoding="utf-8") as f:
            html_content = f.read()
        return HTMLResponse(content=html_content)
    except FileNotFoundError:
        return HTMLResponse(content="<h1>Welcome to Sentiment API</h1><p>index.html not found</p>")

import re

@app.post("/predict", response_model=SentimentResponse)
def predict_sentiment(request: CommentRequest):
    url = request.video_url
    
    # Extract the video ID from the URL using Regex
    # Handles: https://youtube.com/watch?v=ID, https://youtu.be/ID, and just ID
    video_id = url
    youtube_regex = (
        r'(https?://)?(www\.)?'
        r'(youtube|youtu|youtube-nocookie)\.(com|be)/'
        r'(watch\?v=|embed/|v/|.+\?v=)?([^&=%\?]{11})')
    match = re.match(youtube_regex, url)
    if match:
        video_id = match.group(6)

    # Scrape comments using youtube-comment-downloader
    try:
        # The library's CLI uses get_comments(youtube_id) natively which is more reliable
        generator = downloader.get_comments(video_id, sort_by=SORT_BY_POPULAR)
        # Limit to top 30 comments
        comments = list(islice(generator, 30))
    except Exception as e:
        import traceback
        traceback.print_exc()
        comments = []
        
    analyzed_comments = []
    pos_count = 0
    neg_count = 0
    neu_count = 0
    
    for c in comments:
        text = c['text']
        scores = analyzer.polarity_scores(text)
        compound_score = scores['compound']
        
        if compound_score >= 0.35:
            sentiment = "Positive"
            pos_count += 1
        elif compound_score <= -0.35:
            sentiment = "Negative"
            neg_count += 1
        else:
            sentiment = "Neutral"
            neu_count += 1
            
        analyzed_comments.append(AnalyzedComment(
            text=text,
            sentiment=sentiment,
            confidence_scores=scores
        ))
        
    total = len(analyzed_comments)
    overall = "Neutral"
    if total > 0:
        if pos_count > neg_count and pos_count >= neu_count:
            overall = "Positive"
        elif neg_count > pos_count and neg_count >= neu_count:
            overall = "Negative"
            
    return SentimentResponse(
        total_comments_analyzed=total,
        positive_count=pos_count,
        negative_count=neg_count,
        neutral_count=neu_count,
        overall_sentiment=overall,
        comments=analyzed_comments
    )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
