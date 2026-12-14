# Noir — Machine Learning Methodology

> Version 2 · Content-based movie discovery and metadata-based explainability

[Back to README](../README.md) · [System architecture](ARCHITECTURE.md)

## 1. Objective

Noir recommends films with content characteristics similar to a selected movie. It uses a fitted TF-IDF representation and cosine similarity rather than collaborative filtering or a trained rating predictor. Selecting a movie is sufficient; accounts and viewing histories are not required.

The offline notebooks construct the catalogue, vectors and explanation metadata. At runtime, FastAPI loads the existing artifacts and ranks movies by ID. TMDB supplies display metadata, not the recommendation vectors.

## 2. Dataset and exploratory analysis

The notebooks use the [TMDB 5000 Movie Dataset](https://www.kaggle.com/datasets/tmdb/tmdb-movie-metadata).

| Input | Recorded shape | Role |
|---|---:|---|
| `data/tmdb_5000_movies.csv` | 4,803 × 20 | Movie descriptions, IDs, genres, keywords and other attributes |
| `data/tmdb_5000_credits.csv` | 4,803 × 4 | Movie IDs, titles, cast and crew |

`01_data_exploration.ipynb` inspects column names, data types, descriptive statistics, missing values and duplicate records. It also plots missing-value counts and the distribution of average movie ratings (20 histogram bins with KDE).

### Recorded data-quality findings

| Movie field | Missing values |
|---|---:|
| Homepage | 3,091 |
| Tagline | 844 |
| Overview | 3 |
| Runtime | 2 |
| Release date | 1 |

No other movie fields had missing values in the saved output. The credits table had no missing values. Both tables had zero duplicate rows and zero duplicate movie IDs.

Ratings, popularity, budget and revenue are explored but are not features in the implemented recommendation model.

## 3. Offline pipeline

```mermaid
flowchart TD
    A[Movies CSV] --> C[Join by movie ID]
    B[Credits CSV] --> C
    C --> D[Clean and extract features]
    D --> E[Combine normalized tags]
    E --> F[processed_movies.csv]
    F --> G[Fit TF-IDF]
    G --> H[CSR feature matrix]
    H --> I[Save model artifacts]
    C --> J[Extract human-readable metadata]
    J --> K[movie_metadata.json]
```

### Preprocessing

`02_data_preprocessing.ipynb` performs the following operations:

1. Inner-join movies and credits using `movies.id` and `credits.movie_id`, with `validate="one_to_one"`.
2. Drop the redundant `movie_id` column and retain `id`, `title`, `overview`, `genres`, `keywords`, `cast` and `crew`.
3. Drop records missing IDs or titles; fill missing overviews with an empty string and missing serialized metadata with `"[]"`.
4. Remove duplicate IDs and reset the row index.
5. Parse serialized metadata using `ast.literal_eval`, extracting names and directors.
6. Split overviews into words; remove spaces inside individual genre, keyword, cast and director names.
7. Concatenate feature lists, join them with spaces and lowercase the resulting text.
8. Export `id`, `title` and `tags` to `data/processed_movies.csv` without a CSV index.

The join produces 4,803 rows and 22 columns before feature selection. The final output has 4,803 rows and three columns.

| Validation | Recorded result |
|---|---:|
| Missing values | 0 |
| Duplicate IDs | 0 |
| Empty tags | 0 |

### Feature engineering

| Feature | Extraction |
|---|---|
| Overview | Whitespace-separated words |
| Genres | All genre names |
| Keywords | All keyword names |
| Cast | First three listed cast names |
| Director | All crew members whose job equals `Director` |

Multiword metadata becomes a single token: `Science Fiction` becomes `sciencefiction`, and `Christopher Nolan` becomes `christophernolan` after lowercasing.

For each movie, the document is:

$$
D_i = \operatorname{lower}(\operatorname{join}(\text{overview} + \text{genres} + \text{keywords} + \text{cast} + \text{director}))
$$

Here, addition denotes list concatenation, not numerical addition. The fields are concatenated once; there are no explicit feature-specific weights, stemming, lemmatization or neural embeddings in the supplied preprocessing code. Repeated terms can still influence term frequency.

For example, Interstellar's recorded tags include `sciencefiction`, `wormhole`, `spacetravel`, `blackhole`, `matthewmcconaughey` and `christophernolan`, alongside its synopsis.

## 4. TF-IDF vectorization

`03_recommendation_engine.ipynb` configures scikit-learn as follows:

```python
tfidf = TfidfVectorizer(
    max_features=10000,
    stop_words="english"
)

vectors = tfidf.fit_transform(movies["tags"])
```

| Property | Value |
|---|---|
| Maximum vocabulary | 10,000 features |
| Stop words | English |
| Actual vector matrix shape | 4,803 × 10,000 |
| Representation | SciPy CSR sparse matrix |

Other vectorizer settings are not explicitly overridden by the notebook. Under the standard scikit-learn defaults, the model uses word unigrams, raw term counts, smoothed IDF and L2 normalization.

For term \(t\) in document \(d\), the smoothed inverse document frequency is:

$$
\operatorname{idf}(t)=\ln\left(\frac{1+N}{1+\operatorname{df}(t)}\right)+1
$$

where \(N\) is the number of documents and \(\operatorname{df}(t)\) counts documents containing the term.

The unnormalized weight is:

$$
w_{t,d}=\operatorname{tf}(t,d)\operatorname{idf}(t)
$$

L2 normalization scales each nonzero document vector to unit length:

$$
\hat{\mathbf v}_d=\frac{\mathbf v_d}{\|\mathbf v_d\|_2}
$$

These equations explain the standard vectorizer configuration; the notebook uses the library implementation rather than manually implementing them.

Rare, informative terms can receive higher IDF weights than widely occurring terms. Sparse storage avoids explicitly retaining every zero in the 48,030,000 possible matrix positions.

## 5. Cosine similarity and ranking

Cosine similarity measures the angle between two feature vectors:

$$
s(i,j)=\frac{\mathbf v_i\cdot\mathbf v_j}{\|\mathbf v_i\|_2\|\mathbf v_j\|_2}
$$

With nonnegative TF-IDF vectors, scores are normally between zero and one (subject to floating-point precision). A larger score indicates greater similarity in the fitted feature space, not a probability that the user will enjoy the film.

### Notebook prototype versus deployed engine

| Behaviour | Notebook prototype | Runtime (`src/recommender.py`) |
|---|---|---|
| Lookup | Case-insensitive exact title | Movie ID |
| Similarity computation | Full 4,803 × 4,803 matrix | Selected row against all vectors |
| Ranking | Descending score | Descending score |
| Selected movie | Excluded | Excluded |
| Zero-similarity movies | Not explicitly excluded | Excluded |
| Score precision | Rounded to four decimals | Raw score retained |
| Unknown movie | Returns a message | Raises `ValueError` at engine level |

The full notebook similarity matrix contains 23,068,809 positions. The runtime computes a single row of similarities instead, avoiding storage of a full pairwise matrix.

Runtime implementation, simplified:

```python
scores = cosine_similarity(vectors[movie_index], vectors).flatten()
ranked_indices = np.argsort(-scores)
ranked_indices = [
    i for i in ranked_indices
    if i != movie_index and scores[i] > 0
][:top_n]
```

The engine returns movie IDs, titles and similarity scores. The API caches up to 256 ranked movie queries, computing up to 40 results per selected ID and slicing for the requested count. A movie may yield fewer results if insufficient positive-similarity candidates exist.

The query uses sparse vector multiplication plus ranking. Full sorting is approximately \(O(N\log N)\) for \(N\) candidate scores; similarity computation also depends on the sparsity and dimensionality of the matrix. This is a complexity description, not a measured timing guarantee.

## 6. Explainable recommendations

`04_explainable_recommendations.ipynb` independently joins the original movie and credits files by ID. It extracts genres, keywords, the first three cast members and all directors, preserving human-readable names rather than merging spaces or lowercasing them.

The notebook writes `data/movie_metadata.json` with string movie IDs as keys and title, genres, keywords, cast and directors as values. Its saved output records 4,803 entries.

At runtime, `backend/services/explainer.py` loads this JSON through a one-entry LRU cache. It compares corresponding lists using sorted set intersections:

```python
def find_common_features(first, second):
    return sorted(set(first).intersection(set(second)))
```

For each movie pair, it returns common genres, cast, directors and keywords, or `None` if metadata is missing. The explanation function caches up to 1,024 movie pairs.

```mermaid
flowchart LR
    A[Selected movie ID] --> C[Lookup metadata]
    B[Recommended movie ID] --> C
    C --> D[Compare each feature category]
    D --> E[Sorted shared attributes]
    E --> F[Why this movie?]
```

These explanations are descriptive overlaps, not exact TF-IDF feature attributions. Overview terms may influence ranking without appearing in an explanation. Matching names are exact string matches; semantic equivalence is not inferred.

## 7. Serialized artifacts and reproducibility

| Artifact | Generated by | Purpose |
|---|---|---|
| `data/processed_movies.csv` | Notebook 02 | Cleaned ID, title and tags |
| `models/movies.pkl` | Notebook 03 | Movie IDs and titles |
| `models/tfidf.pkl` | Notebook 03 | Fitted vectorizer |
| `models/vectors.pkl` | Notebook 03 | Sparse TF-IDF matrix |
| `data/movie_metadata.json` | Notebook 04 | Explanation metadata |

`load_models()` loads `movies.pkl` and `vectors.pkl`, resets the movie row index, and checks that catalogue length equals the vector row count. The vectorizer itself is not required for normal existing-movie recommendations. Matching row order is essential; the count check alone cannot detect a reordered catalogue.

To reproduce the artifacts, from the repository root (with Python 3.14.2 and the development environment configured):

```bash
python -m pip install -r requirements-dev.txt
mkdir -p models
cd notebooks
jupyter lab
```

If JupyterLab is not installed, use the available Jupyter Notebook interface (`jupyter notebook`). Run notebooks 01 through 04 in order with the notebook working directory set to `notebooks/`, so their relative data and model paths resolve.

Keep the original CSV files in `data/`. Review generated artifacts and rerun backend tests after any regeneration. Avoid retraining or overwriting artifacts on a production instance.

**Security:** Pickle files can execute arbitrary code when loaded. Only load trusted project artifacts. Reproduce models using the pinned dependencies to reduce serialization compatibility issues.

## 8. Recorded qualitative evaluation

The following are saved outputs from notebook 03, not newly executed benchmarks.

### Interstellar

| Rank | Recommended movie | Cosine similarity |
|---:|---|---:|
| 1 | Contact | 0.1570 |
| 2 | Space Pirate Captain Harlock | 0.1567 |
| 3 | Apollo 13 | 0.1553 |
| 4 | The Martian | 0.1405 |
| 5 | Space Cowboys | 0.1401 |

### Other sample queries

| Selected film | First recommendation | Score |
|---|---|---:|
| The Dark Knight | The Dark Knight Rises | 0.4259 |
| Avatar | Aliens | 0.1782 |
| Titanic | Raise the Titanic | 0.2551 |

The notebook additionally demonstrates that lowercase `interstellar` returns the same ranked list and that an unknown title (`RandomMovie123`) returns a not-found message.

These examples are qualitative sanity checks: shared genres, themes or franchise relationships can be inspected, but individual relevance judgments are subjective. The scores are not model accuracy metrics.

### Evaluation boundaries

- No train/test split, ground-truth relevance labels or user interaction dataset is shown.
- No Precision@K, Recall@K, NDCG, MAP or formal accuracy measurement is reported.
- The backend regression suite verifies application behaviour, not recommendation relevance.
- Saved notebook outputs are evidence of earlier executions; this document does not claim that the notebooks were rerun.
- The notebooks contain pandas deprecation warnings concerning `inplace` operations; these may need adjustment for future library versions.

## 9. Limitations and future development

| Limitation | Implication |
|---|---|
| Fixed 4,803-movie catalogue | Live TMDB metadata does not add new recommendation candidates |
| Lexical TF-IDF representation | Synonyms and deeper semantic relationships may be missed |
| Metadata quality and coverage | Incomplete or inconsistent tags can reduce relevance |
| No personal interaction history | Rankings depend on the selected movie, not an individual taste profile |
| Top-three cast restriction | Other shared performers are not represented |
| No explicit feature weights | Plot and metadata influences are not independently calibrated |
| Exact metadata intersections | Explanations are limited to recorded common attributes |

Possible future work includes expanded catalogue ingestion, semantic embeddings, hybrid and collaborative filtering, explicit relevance evaluation and improved explanation fidelity. These are prospective directions, not implemented capabilities.

## 10. Source map

| Source | Sections supported |
|---|---|
| [`01_data_exploration.ipynb`](../notebooks/01_data_exploration.ipynb) | Dataset shapes, missing values, duplicates, exploratory plots |
| [`02_data_preprocessing.ipynb`](../notebooks/02_data_preprocessing.ipynb) | Merge, cleaning, feature extraction and tags |
| [`03_recommendation_engine.ipynb`](../notebooks/03_recommendation_engine.ipynb) | TF-IDF settings, matrix shapes, sample rankings, serialization |
| [`04_explainable_recommendations.ipynb`](../notebooks/04_explainable_recommendations.ipynb) | Human-readable metadata and JSON export |
| [`src/recommender.py`](../src/recommender.py) | Runtime model loading and ranking |
| [`backend/services/explainer.py`](../backend/services/explainer.py) | Shared attributes and explanation cache |
| [`backend/main.py`](../backend/main.py) | API integration and ranking cache |

---

Noir — Every great film leads to another.
