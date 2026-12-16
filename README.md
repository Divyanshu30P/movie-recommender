# 🎬 Movie Recommender

![Movie Recommender](thumbnail.png)

A machine learning project that suggests movies based on a user's past ratings, with a simple web interface built in Streamlit.

> **Status:** Early stage. This project is proposed for **Open Source Code Camp 2.0** (AI & ML track, slot 1). Contributors are welcome.

## Why this project?

Choosing what to watch takes time. This project learns from the movies you have rated and suggests new ones you are likely to enjoy. It is a beginner-friendly way to learn recommendation systems, from data cleaning to a working web app.

## Planned features

- [ ] Load and clean a public movie ratings dataset
- [ ] Content-based recommendations (similar genres and tags)
- [ ] Collaborative filtering (users with similar tastes)
- [ ] Evaluate models with RMSE and precision@k
- [ ] Streamlit web app: pick movies, rate them, get recommendations
- [ ] Show movie details (title, year, genres) in the results
- [ ] Unit tests and basic documentation

## Tech stack

| Area | Tools |
|------|-------|
| Language | Python 3.10+ |
| ML | scikit-learn, pandas, NumPy |
| Web UI | Streamlit |
| Dataset | [MovieLens](https://grouplens.org/datasets/movielens/) (small version for development) |

## Project structure (planned)

```
movie-recommender/
├── data/            # datasets (not committed if large)
├── notebooks/       # exploration and experiments
├── src/             # recommendation code
├── app.py           # Streamlit app
├── requirements.txt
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

# 3. Install dependencies (once requirements.txt is added)
pip install -r requirements.txt

# 4. Run the app (once app.py is added)
streamlit run app.py
```

## How you can help

Help is needed in these areas:

- **Model accuracy:** try new algorithms and compare results
- **Datasets:** add data loading and cleaning scripts
- **Web UI:** improve the Streamlit interface and design
- **Testing and docs:** write tests and improve the guides

Good first tasks:

1. Add a `requirements.txt`
2. Write a script that loads and cleans the MovieLens data
3. Build a simple "most popular movies" baseline

## Contributing

1. Fork this repository
2. Create a branch: `git checkout -b feature/your-feature`
3. Make your changes and commit: `git commit -m "Add: short description"`
4. Push to your fork: `git push origin feature/your-feature`
5. Open a pull request and describe what you changed and why

Please keep each pull request focused on one change, and write code you can explain.

## Roadmap

1. **Week 1:** data loading, cleaning and a baseline model
2. **Week 2:** content-based and collaborative filtering
3. **Week 3:** Streamlit app and evaluation
4. **Week 4:** tests, documentation and polish

## License

No license has been chosen yet. A permissive license (such as MIT) will be added before accepting outside contributions.

## Maintainer

**Rithesh Ramavath** ([@ramavath-rithesh](https://github.com/ramavath-rithesh))
