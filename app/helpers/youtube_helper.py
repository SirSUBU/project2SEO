import os
import requests

def search_youtube(course, topic):
    api_key = os.getenv("YOUTUBE_API_KEY")

    if not api_key:
        query = f"{course} {topic} tutorial"
        return[{
            "title": "Search YouTube",
            "url":f"https://www.youtube.com/results?search_query={query.replace(' ', '+')}"
        }]
    query = f"{course} {topic} tutorial"

    url = (
       "https://www.googleapis.com/youtube/v3/search"
       f"?part=snippet&q={query}"
       "&type=video"
       "&maxResults=5"
       f"&key={api_key}"
    )

    response = requests.get(url)

    if response.status_code != 200:
        return []
    
    data = response.json()

    videos = []

    for item in data.get("items", []):
        videos.append({
            "title": item["snippet"]["title"],
            "url": f"https://www.youtube.com/watch?v={item['id']['videoId']}"
        })
    return videos