"""Small client for The Movie Database (TMDB) API.

TMDB covers movies from every country, including new releases, so the app is
not limited to the old MovieLens dataset.

Get a free API key: https://www.themoviedb.org/settings/api
Never commit the key to GitHub. Provide it as an environment variable:
    export TMDB_API_KEY="your_key_here"
or in .streamlit/secrets.toml:
    TMDB_API_KEY = "your_key_here"

This product uses the TMDB API but is not endorsed or certified by TMDB.
"""

import os
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import date, timedelta

import requests

BASE_URL = "https://api.themoviedb.org/3"
IMAGE_URL = "https://image.tmdb.org/t/p/w342"
THUMB_URL = "https://image.tmdb.org/t/p/w92"

# Movie details never change much, so keep them for the life of the app
_DETAILS_CACHE = {}

# Display name -> TMDB original_language code
LANGUAGES = {
    "Any language": None,
    "English": "en",
    "Hindi": "hi",
    "Telugu": "te",
    "Tamil": "ta",
    "Malayalam": "ml",
    "Kannada": "kn",
    "Korean": "ko",
    "Japanese": "ja",
    "Chinese": "zh",
    "French": "fr",
    "Spanish": "es",
    "German": "de",
    "Italian": "it",
    "Turkish": "tr",
    "Thai": "th",
}


class TMDBError(Exception):
    """Raised when the TMDB API cannot be used (missing key, bad key, no network)."""


def normalize(movie):
    """Turn a raw TMDB movie into a small, predictable dict."""
    release = movie.get("release_date") or ""
    poster = movie.get("poster_path")
    genre_ids = movie.get("genre_ids") or [g["id"] for g in movie.get("genres", [])]
    return {
        "id": movie["id"],
        "title": movie.get("title") or movie.get("original_title") or "Untitled",
        "year": release[:4],
        "release_date": release,
        "overview": movie.get("overview") or "",
        "poster": f"{IMAGE_URL}{poster}" if poster else None,
        "poster_small": f"{THUMB_URL}{poster}" if poster else None,
        "language": movie.get("original_language") or "",
        "rating": movie.get("vote_average") or 0.0,
        "votes": movie.get("vote_count") or 0,
        "genre_ids": genre_ids,
    }


class TMDBClient:
    def __init__(self, api_key=None):
        self.api_key = api_key or os.environ.get("TMDB_API_KEY")
        if not self.api_key:
            raise TMDBError("No TMDB API key found. Set TMDB_API_KEY first.")

    def _get(self, path, **params):
        """Call TMDB. Slow or flaky connections are retried a few times."""
        params["api_key"] = self.api_key
        attempts = 3
        for attempt in range(attempts):
            last_try = attempt == attempts - 1
            try:
                # (seconds to connect, seconds to wait for the answer)
                response = requests.get(f"{BASE_URL}{path}", params=params, timeout=(8, 25))
            except (requests.Timeout, requests.ConnectionError) as exc:
                if last_try:
                    raise TMDBError(
                        "TMDB is not responding. Check your internet, try again in a minute, "
                        "or switch network / DNS (for example 1.1.1.1)."
                    ) from exc
                time.sleep(1.5 * (attempt + 1))
                continue
            except requests.RequestException as exc:
                raise TMDBError(f"Could not reach TMDB: {exc}") from exc

            if response.status_code in (429, 500, 502, 503, 504) and not last_try:
                time.sleep(1.5 * (attempt + 1))
                continue
            if response.status_code == 401:
                raise TMDBError("TMDB rejected the API key. Check that it is correct.")
            if not response.ok:
                raise TMDBError(f"TMDB error {response.status_code}")
            return response.json()

    def genres(self):
        """Return {genre_name: genre_id}."""
        data = self._get("/genre/movie/list", language="en-US")
        return {g["name"]: g["id"] for g in data["genres"]}

    def search(self, query, page=1):
        """Search all movies worldwide by title."""
        data = self._get("/search/movie", query=query, page=page, include_adult="false")
        return [normalize(m) for m in data.get("results", [])]

    def new_releases(self, language=None, genre_id=None, days=120, min_votes=5, page=1):
        """Recent releases (up to today), most popular first."""
        today = date.today()
        params = {
            "sort_by": "popularity.desc",
            "primary_release_date.gte": (today - timedelta(days=days)).isoformat(),
            "primary_release_date.lte": today.isoformat(),
            "vote_count.gte": min_votes,
            "include_adult": "false",
            "page": page,
        }
        if language:
            params["with_original_language"] = language
        if genre_id:
            params["with_genres"] = genre_id
        data = self._get("/discover/movie", **params)
        return [normalize(m) for m in data.get("results", [])]

    def details(self, movie_id):
        """Full details for one movie (poster, overview, language, genres)."""
        if movie_id not in _DETAILS_CACHE:
            _DETAILS_CACHE[movie_id] = normalize(self._get(f"/movie/{movie_id}"))
        return _DETAILS_CACHE[movie_id]

    def details_many(self, movie_ids, workers=8):
        """Fetch several movies at once. Movies that fail are skipped."""
        def fetch(movie_id):
            try:
                return movie_id, self.details(movie_id)
            except TMDBError:
                return movie_id, None

        with ThreadPoolExecutor(max_workers=workers) as pool:
            return {i: d for i, d in pool.map(fetch, movie_ids) if d}

    def recommendations(self, movie_id, pages=2):
        """Movies that TMDB users who liked this movie also liked."""
        results = []
        for page in range(1, pages + 1):
            data = self._get(f"/movie/{movie_id}/recommendations", page=page)
            results.extend(normalize(m) for m in data.get("results", []))
            if page >= data.get("total_pages", 1):
                break
        return results


def aggregate_recommendations(my_ratings, fetch_recs, n=10, language=None, min_votes=10):
    """Combine recommendations from every movie the user liked.

    my_ratings: {tmdb_movie_id: rating from 0.5 to 5}
    fetch_recs: function(movie_id) -> list of normalized movies
    Movies the user rated 3.5 or higher vote for their recommendations, and a
    higher rating means a stronger vote. A movie recommended by several liked
    movies rises to the top. Movies already rated are never suggested.
    """
    scores, info = {}, {}
    for movie_id, rating in my_ratings.items():
        if rating < 3.5:
            continue
        weight = rating - 3.0
        recs = fetch_recs(movie_id)
        for rank, movie in enumerate(recs):
            if movie["id"] in my_ratings or movie["votes"] < min_votes:
                continue
            if language and movie["language"] != language:
                continue
            position = 1.0 - 0.5 * rank / max(len(recs), 1)  # earlier = better
            scores[movie["id"]] = scores.get(movie["id"], 0.0) + weight * position
            info[movie["id"]] = movie
    ranked = sorted(scores, key=scores.get, reverse=True)[:n]
    return [(info[i], scores[i]) for i in ranked]