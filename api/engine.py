"""Loads the team's outputs once and answers every API question from memory."""

import ast
import json
import os
import re
import sys
import unicodedata
from pathlib import Path

import numpy as np
import pandas as pd
from rank_bm25 import BM25Okapi
from sklearn.feature_extraction.text import TfidfVectorizer

API_DIR = Path(__file__).resolve().parent
sys.path.append(str(API_DIR.parent / "src"))
from semantic_search import _load_model, load_embeddings, load_papers  # noqa: E402

SEMANTIC_WEIGHT = 0.6      # hybrid = 0.6 * semantic + 0.4 * BM25
DUPLICATE_SIMILARITY = 0.97


def data_path(env_name, filename):
    """A file is read from its own env variable, or from PAPERFINDER_DATA (default api/data)."""
    folder = Path(os.environ.get("PAPERFINDER_DATA", API_DIR / "data"))
    path = Path(os.environ.get(env_name, folder / filename))
    if not path.exists():
        raise FileNotFoundError(f"Missing file: {path} (set {env_name} or PAPERFINDER_DATA)")
    return path


def tokenize(text):
    """Same tokens as gensim.simple_preprocess(deacc=True), used in BM25.ipynb."""
    text = unicodedata.normalize("NFD", str(text).lower())
    text = "".join(ch for ch in text if unicodedata.category(ch) != "Mn")
    return [t for t in re.findall(r"[^\W\d]+", text) if 2 <= len(t) <= 15 and not t.startswith("_")]


def parse_authors(value):
    if isinstance(value, str):
        try:
            value = ast.literal_eval(value)
        except (ValueError, SyntaxError):
            value = [value]
    return [str(a) for a in value] if isinstance(value, (list, tuple, np.ndarray)) else []


class Engine:
    def __init__(self, papers, embeddings, model, clusters):
        """papers needs: paper_id, title, abstract, authors, year, venue, n_citation, cluster_id."""
        if len(papers) != len(embeddings):
            raise ValueError(f"papers has {len(papers)} rows but embeddings has {len(embeddings)}")
        self.papers = papers.reset_index(drop=True)
        for col in ("title", "abstract"):
            self.papers[col] = self.papers[col].fillna("").astype(str)
        self.papers["venue"] = self.papers["venue"].fillna("Unknown").astype(str)
        for col in ("year", "n_citation"):
            self.papers[col] = pd.to_numeric(self.papers[col], errors="coerce").fillna(0).astype(int)
        self.embeddings = np.asarray(embeddings, dtype=np.float32)
        self.model = model
        self.clusters = clusters                     # list of dicts, same shape as mock.js
        self.row_of = {pid: i for i, pid in enumerate(self.papers["paper_id"])}
        titles, abstracts = self.papers["title"], self.papers["abstract"]
        self.bm25 = BM25Okapi([tokenize(t) * 2 + tokenize(a) for t, a in zip(titles, abstracts)])
        self._tfidf = None                           # built on the first comparison

    @classmethod
    def from_files(cls):
        papers = load_papers(data_path("PAPERFINDER_PAPERS", "dblp_100k_preprocessed.parquet"))
        embeddings = load_embeddings(data_path("PAPERFINDER_EMBEDDINGS", "embeddings.npy"))

        # cluster ids come from Clustering_Tuning.ipynb, matched by paper id
        assigned = pd.read_csv(data_path("PAPERFINDER_CLUSTERS", "paper_clusters.csv"), dtype={"id": str})
        papers["cluster_id"] = papers["paper_id"].map(dict(zip(assigned["id"], assigned["cluster_id"])))
        missing = int(papers["cluster_id"].isna().sum())
        if missing:
            raise ValueError(f"{missing} papers have no cluster in paper_clusters.csv")
        papers["cluster_id"] = papers["cluster_id"].astype(int)

        summary = pd.read_csv(data_path("PAPERFINDER_SUMMARY", "cluster_summary.csv"))
        names = json.loads((API_DIR / "cluster_labels.json").read_text(encoding="utf-8"))
        clusters = []
        for row in summary.itertuples():
            words = [w.strip() for w in row.top_10_words.split(",")]
            known = names.get(str(row.cluster_id))
            # a hand-written label is only trusted if the cluster is still the same one
            same = known and known["paper_count"] == row.papers and len(set(words) & set(known["top_words"])) >= 5
            clusters.append({
                "id": int(row.cluster_id),
                "label": known["label"] if same else " / ".join(words[:3]).title(),
                "top_words": words,
                "paper_count": int(row.papers),
                "paper_ids": [],
            })
        return cls(papers, embeddings, _load_model(), clusters)

    # ---------- shapes ----------
    def paper(self, row, score=None, similar=True):
        p = self.papers.iloc[int(row)]
        out = {
            "id": str(p["paper_id"]),
            "title": p["title"],
            "authors": parse_authors(p.get("authors")),
            "year": int(p["year"]),
            "venue": p["venue"],
            "citations": int(p["n_citation"]),
            "abstract": p["abstract"],
            "cluster_id": int(p["cluster_id"]),
        }
        if similar:
            out["similar_ids"] = [str(self.papers["paper_id"].iat[i]) for i, _ in self.similar_rows(row, 5)]
        if score is not None:
            out["score"] = round(float(score), 4)
        return out

    # ---------- recommendation ----------
    def similar_rows(self, row, k=5):
        scores = self.embeddings @ self.embeddings[row]
        scores[row] = -np.inf
        k = min(k, len(scores) - 1)
        if k <= 0:
            return []
        top = np.argpartition(-scores, k - 1)[:k]
        return [(int(i), float(scores[i])) for i in top[np.argsort(-scores[top])]]

    # ---------- search ----------
    def semantic_scores(self, query):
        q = self.model.encode([query], convert_to_numpy=True, normalize_embeddings=True)[0]
        return self.embeddings @ q.astype(np.float32)

    def bm25_scores(self, query):
        return np.asarray(self.bm25.get_scores(tokenize(query)), dtype=np.float32)

    def tfidf_scores(self, query):
        if self._tfidf is None:
            vec = TfidfVectorizer(stop_words="english", sublinear_tf=True, max_features=100_000)
            matrix = vec.fit_transform(self.papers["title"] + " " + self.papers["abstract"])
            self._tfidf = (vec, matrix)
        vec, matrix = self._tfidf
        return (matrix @ vec.transform([query]).T).toarray().ravel()

    def scores(self, query, method):
        if method == "semantic":
            return self.semantic_scores(query)
        if method == "bm25":
            return self.bm25_scores(query)
        if method == "tfidf":
            return self.tfidf_scores(query)
        bm25 = self.bm25_scores(query)
        if bm25.max() > 0:
            bm25 = np.clip(bm25 / bm25.max(), 0, 1)
        semantic = np.clip(self.semantic_scores(query), 0, 1)
        return SEMANTIC_WEIGHT * semantic + (1 - SEMANTIC_WEIGHT) * bm25

    def filter_mask(self, year_min=None, year_max=None, venue=None, cluster=None):
        df = self.papers
        mask = np.ones(len(df), dtype=bool)
        if year_min is not None:
            mask &= (df["year"] >= year_min).to_numpy()
        if year_max is not None:
            mask &= (df["year"] <= year_max).to_numpy()
        if venue:
            mask &= (df["venue"].str.lower() == venue.lower()).to_numpy()
        if cluster is not None:
            mask &= (df["cluster_id"] == cluster).to_numpy()
        return mask

    def search(self, query, method="hybrid", top_k=10, **filters):
        scores = self.scores(query, method)
        candidates = np.flatnonzero(self.filter_mask(**filters))
        if method in ("bm25", "tfidf"):              # zero means no word matched
            candidates = candidates[scores[candidates] > 0]
        order = candidates[np.argsort(-scores[candidates], kind="stable")]

        chosen = []                                  # skip near-duplicate papers
        for row in order:
            if chosen and np.max(self.embeddings[chosen] @ self.embeddings[row]) > DUPLICATE_SIMILARITY:
                continue
            chosen.append(int(row))
            if len(chosen) == top_k:
                break
        return [self.paper(i, scores[i]) for i in chosen]
