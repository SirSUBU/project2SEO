import os
import spotipy
from spotipy.oauth2 import SpotifyClientCredentials

def get_study_playlists():
    client_id = os.getenv("SPOTIFY_CLIENT_ID")
    client_secret = os.getenv("SPOTIFY_CLIENT_SECRET")

    if not client_id or not client_secret:
        return [{
            "title": "Deep Focus",
            "url": "https://open.spotify.com/playlist/37i9dQZF1DWZeKCadgRdKQ"

        }]
    
    try:
        auth = SpotifyClientCredentials(
            client_id=client_id,
            client_secret=client_secret
        )

        sp = spotipy.Spotipy(auth_manager=auth)

        results = sp.search(
            q="study music",
            type="playlist",
            limit=5
        )

        playlists = []

        for item in results["playlists"]["items"]:
            playlists.append({
                "title": item["name"],
                "url": item["external_urls"]["spotify"]
            })

        return playlists
    
    except Exception:
        return [{
            "title": "Deep Focus",
            "url": "https://open.spotify.com/playlist/37i9dQZF1DWZeKCadgRdKQ"
        }]
