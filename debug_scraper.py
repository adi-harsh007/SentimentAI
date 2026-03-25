from youtube_comment_downloader import *

print("Starting test...")
downloader = YoutubeCommentDownloader()
try:
    url = "https://www.youtube.com/watch?v=dQw4w9WgXcQ"
    print(f"Fetching from {url}...")
    generator = downloader.get_comments_from_url(url, sort_by=SORT_BY_POPULAR)
    print("Generator created.")
    
    count = 0
    for comment in generator:
        print(f"Found: {comment['text'][:50]}...")
        count += 1
        if count >= 3:
            break
            
    print(f"Test complete. Found {count} comments.")
except Exception as e:
    import traceback
    print(f"FAILED WITH EXCEPTION:")
    traceback.print_exc()
