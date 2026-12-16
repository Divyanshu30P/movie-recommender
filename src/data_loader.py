"""Load and clean the MovieLens "small" dataset.

Usage:
    python src/data_loader.py              # downloads data if needed, prints a summary
    python src/data_loader.py --data-dir path/to/ml-latest-small

In other code:
    from data_loader import load_data
    ratings, movies = load_data()
"""

import argparse
import urllib.request
import zipfile
from pathlib import Path

import pandas as pd

DATASET_URL = "https://files.grouplens.org/datasets/movielens/ml-latest-small.zip"
DEFAULT_DATA_DIR = Path("data") / "ml-latest-small"


def download_dataset(data_dir=DEFAULT_DATA_DIR):
    """Download and unzip MovieLens small into `data_dir` if it is not there yet."""
    data_dir = Path(data_dir)
    if (data_dir / "ratings.csv").exists() and (data_dir / "movies.csv").exists():
        return data_dir

    data_dir.parent.mkdir(parents=True, exist_ok=True)
    zip_path = data_dir.parent / "ml-latest-small.zip"

    print(f"Downloading MovieLens small from {DATASET_URL} ...")
    urllib.request.urlretrieve(DATASET_URL, zip_path)

    with zipfile.ZipFile(zip_path) as zf:
        zf.extractall(data_dir.parent)
    zip_path.unlink()

    return data_dir


def clean_ratings(ratings):
    """Drop missing values and duplicates, and convert timestamps to dates."""
    ratings = ratings.dropna(subset=["userId", "movieId", "rating"]).copy()
    ratings = ratings.drop_duplicates(subset=["userId", "movieId"], keep="last")
    ratings["timestamp"] = pd.to_datetime(ratings["timestamp"], unit="s")
    return ratings.reset_index(drop=True)


def clean_movies(movies):
    """Drop duplicates, split genres into a list and extract the release year."""
    movies = movies.dropna(subset=["movieId", "title"]).copy()
    movies = movies.drop_duplicates(subset=["movieId"])

    # "Action|Comedy" -> ["Action", "Comedy"]; "(no genres listed)" -> []
    movies["genres"] = movies["genres"].fillna("").apply(
        lambda g: [] if g in ("", "(no genres listed)") else g.split("|")
    )

    # "Toy Story (1995)" -> 1995 (missing if the title has no year)
    movies["year"] = pd.to_numeric(
        movies["title"].str.extract(r"\((\d{4})\)\s*$")[0], errors="coerce"
    ).astype("Int64")

    return movies.reset_index(drop=True)


def load_data(data_dir=DEFAULT_DATA_DIR, download=True):
    """Return cleaned (ratings, movies) DataFrames.

    ratings columns: userId, movieId, rating, timestamp
    movies columns:  movieId, title, genres (list), year
    """
    data_dir = Path(data_dir)
    if download:
        data_dir = download_dataset(data_dir)

    ratings_path = data_dir / "ratings.csv"
    movies_path = data_dir / "movies.csv"
    if not ratings_path.exists() or not movies_path.exists():
        raise FileNotFoundError(
            f"Could not find ratings.csv and movies.csv in {data_dir}. "
            "Download MovieLens small or run with download=True."
        )

    ratings = clean_ratings(pd.read_csv(ratings_path))
    movies = clean_movies(pd.read_csv(movies_path))

    # Keep only ratings for movies we know about
    ratings = ratings[ratings["movieId"].isin(movies["movieId"])].reset_index(drop=True)

    return ratings, movies


def load_links(data_dir=DEFAULT_DATA_DIR):
    """Return {movieId: tmdbId} so MovieLens movies can be matched to TMDB posters."""
    path = Path(data_dir) / "links.csv"
    if not path.exists():
        return {}
    links = pd.read_csv(path).dropna(subset=["tmdbId"])
    return dict(zip(links["movieId"].astype(int), links["tmdbId"].astype(int)))


def print_summary(ratings, movies):
    """Print basic counts so we can check that loading worked."""
    print(f"Users:   {ratings['userId'].nunique():,}")
    print(f"Movies:  {len(movies):,}")
    print(f"Ratings: {len(ratings):,}")
    print(f"Rating range: {ratings['rating'].min()} to {ratings['rating'].max()}")


def main():
    parser = argparse.ArgumentParser(description="Load and clean MovieLens data.")
    parser.add_argument("--data-dir", default=str(DEFAULT_DATA_DIR))
    parser.add_argument("--no-download", action="store_true")
    args = parser.parse_args()

    ratings, movies = load_data(args.data_dir, download=not args.no_download)
    print_summary(ratings, movies)


if __name__ == "__main__":
    main()