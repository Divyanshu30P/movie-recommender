# 🎬 Movie Recommender

![Movie Recommender](thumbnail.png)

Discover movies from all over the world. Rate a few you know and get personalised picks, browse the latest releases with posters, or try our own machine learning model trained on MovieLens. Built with Python and Streamlit.

**Live demo:** https://movie-recommender-ffhurarraem3tbhowhawid.streamlit.app/

<!-- Add a screenshot of the app here, for example: ![App screenshot](docs/screenshot.png) -->

> **Status:** Working prototype. Proposed for **Open Source Code Camp 2.0** (AI & ML track, slot 1). Contributors are welcome, see the [open issues](https://github.com/ramavath-rithesh/movie-recommender/issues).

## Features

- [x] Load and clean the MovieLens dataset
- [x] Popularity baseline (weighted rating)
- [x] Content-based recommendations (similar genres)
- [x] Collaborative filtering with matrix factorization (ALS)
- [x] Model evaluation with RMSE and precision@10
- [x] **Worldwide picks:** search any movie from any country, rate it, and get recommendations with posters
- [x] **Latest releases:** new movies filtered by language and genre
- [x] Poster cards with rating, language, year, genres and description
- [x] Dark theme and responsive layout
- [ ] Unit tests and CI
- [ ] Trailers, cast details and streaming availability
- [ ] Save and load your ratings

## How it works

The app has three tabs:

| Tab | What it does | Needs TMDB key |
|-----|--------------|----------------|
| 🌍 Worldwide picks | You rate movies from TMDB. Each movie you rate 3.5 or higher votes for the movies TMDB users also liked, and movies recommended by several of your favourites rank higher. Filter by language. | Yes |
| 🆕 Latest releases | Recent movies from the last 30 to 365 days, most popular first, filtered by language and genre. | Yes |
| 📊 MovieLens model | Our own matrix factorization model (ALS with user and movie biases) trained on MovieLens. Also includes similar movies and popular movies. | No (posters need it) |

## Results

Evaluated on MovieLens small with an 80/20 random split:

| Model | RMSE (lower is better) | Precision@10 (higher is better) |
|-------|------------------------|---------------------------------|
| Global mean | 1.049 | - |
| Movie mean | 0.983 | - |
| Popularity baseline | - | 0.048 |
| **Matrix factorization (ALS, 30 factors)** | **0.862** | **0.079** |

The matrix factorization model beats every baseline on both metrics. Reproduce it with:

```bash
python3 src/recommender.py
```

The worldwide tabs use TMDB data and TMDB's own recommendations, so they are not part of this evaluation.

## Tech stack

| Area | Tools |
|------|-------|
| Language | Python 3.10+ |
| ML | scikit-learn, pandas, NumPy, SciPy |
| Web UI | Streamlit |
| Data | [MovieLens](https://grouplens.org/datasets/movielens/) (model training), [TMDB API](https://www.themoviedb.org/) (worldwide and latest movies, posters) |

## Project structure

```
movie-recommender/
├── .streamlit/
│   └── config.toml      # dark theme
├── data/                # MovieLens, downloaded automatically (not committed)
├── src/
│   ├── data_loader.py   # download, load and clean MovieLens
│   ├── recommender.py   # popularity, content-based and ALS models, evaluation
│   └── tmdb_client.py   # TMDB API client and recommendation logic
├── app.py               # Streamlit app
├── requirements.txt
├── CONTRIBUTING.md
└── README.md
```

## Getting started

```bash
# 1. Clone the repository
git clone https://github.com/ramavath-rithesh/movie-recommender.git
cd movie-recommender

# 2. Create a virtual environment
python -m venv venv
source venv/bin/activate        # on Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. (Optional) Add a free TMDB API key for the worldwide tabs and posters
export TMDB_API_KEY="your_key"

# 5. Run the app
streamlit run app.py
```

MovieLens downloads automatically the first time you run the app.

### Getting a TMDB API key

1. Create a free account at https://www.themoviedb.org
2. Request an API key under **Settings → API** (choose the non-commercial option).
3. Set it as the `TMDB_API_KEY` environment variable, or put it in `.streamlit/secrets.toml`:
   ```toml
   TMDB_API_KEY = "your_key"
   ```
4. **Never commit the key.** `.env` and `.streamlit/secrets.toml` are already in `.gitignore`.

When deploying to Streamlit Community Cloud, add the key under **Settings → Secrets**.

## How you can help

Help is welcome in these areas:

- **Model accuracy:** tune the model and try new approaches (hybrid, implicit feedback)
- **Features:** trailers, cast details, streaming availability, saving ratings
- **Testing and CI:** unit tests and a GitHub Actions workflow
- **Docs:** screenshots, guides and deployment notes

Look for issues labelled [`good first issue`](https://github.com/ramavath-rithesh/movie-recommender/issues). Read [CONTRIBUTING.md](CONTRIBUTING.md) for setup and pull request steps.

## Contributing

1. Pick an issue and comment that you would like to work on it
2. Fork this repository
3. Create a branch: `git checkout -b feature/your-feature`
4. Make your changes and commit: `git commit -m "Add: short description"`
5. Push to your fork: `git push origin feature/your-feature`
6. Open a pull request and describe what you changed and why

Please keep each pull request focused on one change, and write code you can explain.

## Roadmap

- [x] Data loading, cleaning and a baseline model
- [x] Content-based and collaborative filtering with evaluation
- [x] Streamlit app with worldwide search, latest releases and poster cards
- [ ] Unit tests, CI and screenshots
- [ ] Trailers, cast details and streaming availability
- [ ] Faster startup by saving the trained model

## License

This project is licensed under the [MIT License](LICENSE).

## Acknowledgements

- Movie ratings from [MovieLens](https://grouplens.org/datasets/movielens/) by GroupLens.
- Movie data and images from [TMDB](https://www.themoviedb.org/). This product uses the TMDB API but is not endorsed or certified by TMDB.

## Maintainer

**Rithesh Ramavath** ([@ramavath-rithesh](https://github.com/ramavath-rithesh))