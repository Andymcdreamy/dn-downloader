import requests

def test_download_headers():
    url = "http://127.0.0.1:8000/api/download"
    # A short video or just audio for speed. Use a dummy request if possible, 
    # but the server tries to download from YT.
    # Let's use a very short video or a direct link if yt-dlp supports it.
    # Or just a normal YT video, but we interrupt or just check headers.
    
    # Actually, we need to POST valid JSON.
    # Let's try downloading a very short video.
    # "Test Video" - 5 seconds? 
    # https://www.youtube.com/watch?v=jNQXAC9IVRw (Me at the zoo, 18s)
    
    payload = {
        "url": "https://www.youtube.com/watch?v=jNQXAC9IVRw",
        "is_audio": True
    }
    
    print("Sending request...")
    # stream=True so we don't download the whole thing, just headers
    with requests.post(url, json=payload, stream=True) as r:
        print(f"Status Code: {r.status_code}")
        print("Headers:")
        for k, v in r.headers.items():
            print(f"{k}: {v}")
            
if __name__ == "__main__":
    test_download_headers()
