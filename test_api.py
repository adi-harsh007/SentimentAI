import requests
import time

URL = "http://127.0.0.1:8000/predict"

def test_api():
    # Test cases
    comments = [
        "This video is absolutely amazing! I love the content so much.", # Positive
        "This is strictly informative. Thank you.",                      # Neutral
        "Worst video I have ever seen. Completely terrible and awful."   # Negative
    ]
    
    for comment in comments:
        response = requests.post(URL, json={"text": comment})
        if response.status_code == 200:
            result = response.json()
            print(f"Comment: '{comment}'")
            print(f"Prediction: {result['sentiment']}")
            print(f"Scores: {result['confidence_scores']}")
            print("-" * 50)
        else:
            print(f"Error: {response.status_code}")
            print(response.text)

if __name__ == "__main__":
    test_api()
