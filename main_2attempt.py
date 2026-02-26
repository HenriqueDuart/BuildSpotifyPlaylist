import requests
from bs4 import BeautifulSoup
import spotipy
from spotipy.oauth2 import SpotifyOAuth
from dotenv import load_dotenv
import os

load_dotenv()

auth = SpotifyOAuth(
    client_id=os.getenv('SPOTIPY_CLIENT_ID'),
    client_secret=os.getenv('SPOTIPY_CLIENT_SECRET'),
    redirect_uri=os.getenv('SPOTIPY_REDIRECT_URI'),
    scope="playlist-modify-private user-read-private",
    cache_path=".spotipy_cache",
    show_dialog=True,  # force re-consent
    open_browser=True
)

sp = spotipy.Spotify(auth_manager=auth)

# Inspect token
token = auth.get_access_token(as_dict=True)
print("Scopes granted:", token.get("scope"))

# My username and user id
me = sp.me()
print("Logged in as:", me["id"])
user_id = me["id"]

# Create playlist (WORKAROUND: use /me/playlists instead of /users/{id}/playlists)
billboard_playlist = sp._post(
    "me/playlists",
    payload={
        "name": "Today's Billboard Global 200",
        "public": False,
        "description": "Created via Spotipy"
    }
)

#  Get id of the playlist
playlist_id = billboard_playlist["id"]

token = sp.auth_manager.get_access_token(as_dict=True)
print("Scopes granted:", token.get("scope"))

url = 'https://www.billboard.com/charts/billboard-global-200/'
headers = {
    'user-agent':'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/145.0.0.0 Safari/537.36'
}

response = requests.get(url=url, headers=headers)
response.raise_for_status()
webpage = response.text

soup = BeautifulSoup(webpage, 'html.parser')
all_charts = soup.find_all('ul', class_='o-chart-results-list-row')
all_titles = [item.find('h3', id='title-of-a-story').get_text().strip() for item in all_charts]

for song in all_titles:
    results = sp.search(
        q=f"track:{song}",
        type="track",
        limit=1
    )

    # Avoid crashing if Spotify returns no match
    items = results.get("tracks", {}).get("items", [])
    if not items:
        print("Not found:", song)
        continue

    track = items[0]
    track_uri = track["uri"]

    sp.playlist_add_items(
        playlist_id=playlist_id,
        items=[track_uri]
    )