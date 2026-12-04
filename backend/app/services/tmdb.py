
import os
import requests

from dotenv import load_dotenv
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

load_dotenv()

TMDB_BASE_URL = "https://api.themoviedb.org/3"
TMDB_TOKEN = os.getenv("TMDB_BEARER_TOKEN")


# Automatic retry configuration
retry_strategy = Retry(
    total=4,
    connect=4,
    read=2,
    backoff_factor=1,
    status_forcelist=[429, 500, 502, 503, 504],
    allowed_methods=["GET"]
)

session = requests.Session()

adapter = HTTPAdapter(max_retries=retry_strategy)

session.mount("https://", adapter)
session.mount("http://", adapter)


def make_request(endpoint, params=None):
    if not TMDB_TOKEN:
        raise RuntimeError("TMDB token is missing")

    headers = {
        "Authorization": f"Bearer {TMDB_TOKEN}",
        "accept": "application/json",
        "Connection": "close"
    }

    response = session.get(
        f"{TMDB_BASE_URL}{endpoint}",
        headers=headers,
        params=params,
        timeout=(10, 30)
    )

    response.raise_for_status()

    return response.json()


def get_movies(page=1):
    params = {
        "language": "en-US",
        "page": page
    }

    return make_request("/movie/popular", params)


def search_movies(query):
    params = {
        "query": query,
        "language": "en-US"
    }

    return make_request("/search/movie", params)
def get_movie_genres():
    return make_request(
        "/genre/movie/list",
        {"language": "en"}
    )
def get_movie_details(movie_id):
    return make_request(
        f"/movie/{movie_id}",
        {"language": "en-US"}
    )
def get_movie_credits(movie_id):
    return make_request(
        f"/movie/{movie_id}/credits",
        {"language": "en-US"}
    )
def get_movie_runtime(movie_id):
    data = get_movie_details(movie_id)
    return data.get("runtime")
def get_similar_movies(movie_id):
    return make_request(
        f"/movie/{movie_id}/similar",
        {"language": "en-US", "page": 1}
    )