# PaperFinder API

FastAPI service that joins semantic search, BM25, clustering and recommendation.

## Data files
Put these in `api/data/` (not committed to git):

| File | Comes from |
|---|---|
| `dblp_100k_preprocessed.parquet` | preprocessing (`src/data/drive_link.txt`) |
| `embeddings.npy` | `src/semantic_search.py --build`, same data file |
| `paper_clusters.csv` | `notebooks/Clustering_Tuning.ipynb` (Drive folder `paperfinder`) |
| `cluster_summary.csv` | same notebook, same folder |

## Run
From the repository root:

    cd api
    pip install -r requirements.txt
    uvicorn main:app

Interactive docs: http://127.0.0.1:8000/docs

## Test (no data files needed)

    python -m pytest tests

## Endpoints

| GET | Returns |
|---|---|
| `/api/health` | status and counts |
| `/api/search?q=` | `{query, method, count, results}`. Optional: `method` (hybrid, semantic, bm25, tfidf), `top_k`, `year_min`, `year_max`, `venue`, `cluster` |
| `/api/papers/{id}` | one paper with `similar_ids` |
| `/api/papers/{id}/similar` | similar papers |
| `/api/clusters` | all topics |
| `/api/clusters/{id}/papers` | most cited papers of a topic (`limit`, `offset`) |
| `/api/venues` | most common venues, for the venue filter |
| `/api/compare?q=` | top 5 from semantic, TF-IDF and BM25 |

Paper and cluster objects have the same fields as `UI/mock.js` (results also carry `score`).

## For the UI

    const API = "http://127.0.0.1:8000";
    const params = new URLSearchParams({ q: "speech recognition", top_k: 12 });
    const { results } = await (await fetch(`${API}/api/search?${params}`)).json();
    const clusters = await (await fetch(`${API}/api/clusters`)).json();

Things `UI/index.html` has to change when it moves off `mock.js`:
- A similar paper may not be in the current results: load it with `/api/papers/{id}`.
- Fill the venue filter from `/api/venues`; dataset venues are not the names now in the list.
- `p_at_5` and `mrr` are `null` for live queries: show a dash.
- The "27 research clusters" text should use `clusters.length`.
- Escape titles and abstracts before putting them in `innerHTML`.
