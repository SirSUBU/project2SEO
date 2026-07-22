import requests

def search_wikipedia(query):
  url = f"https://en.wikipedia.org/api/rest_v1/page/summary/{query.replace(' ', '_')}"

  response = requests.get(url)

  if response.status_code != 200:
    return None

  data = response.json()

  return {
    "title": data.get("title"),
    "summary": data.get("extract"),
    "url": data.get("content_urls", {})
      .get("desktop", {})
      .get("page")
    "image": data.get("thumbnail", {})
      .get("source")
  }