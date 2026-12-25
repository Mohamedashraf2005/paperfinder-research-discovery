"""Runs on six fake papers: no dataset, embeddings or model download needed."""

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from engine import Engine, parse_authors, tokenize  # noqa: E402
from main import create_app  # noqa: E402

TOPICS = ["speech", "network", "image"]
TITLES = ["Speech recognition models", "Speaker speech audio", "Wireless sensor network",
          "Network routing protocol", "Medical image segmentation", "Image retrieval features"]


def vector(text):
    words = text.lower()
    v = np.array([words.count(t) for t in TOPICS], dtype=np.float32) + 0.01
    return v / np.linalg.norm(v)


class FakeModel:
    def encode(self, texts, **_):
        return np.stack([vector(t) for t in texts])


def make_files(folder):
    papers = pd.DataFrame({
        "id": [f"p{i}" for i in range(6)], "title": TITLES,
        "abstract": [f"A study about {t.lower()} number {i}." for i, t in enumerate(TITLES)],
        "authors": ["['A. One', 'B. Two']"] * 6, "year": [2000, 2005, 2010, 2015, 2018, 2020],
        "venue": ["ICASSP", "ICASSP", "Sensors", "Sensors", None, "CVPR"],
        "n_citation": [5, 50, 1, 2, 3, 4],
    })
    papers.to_parquet(folder / "dblp_100k_preprocessed.parquet")
    emb = np.stack([vector(t) for t in TITLES])
    emb += np.random.default_rng(0).normal(0, 0.15, emb.shape)     # no exact duplicates
    emb /= np.linalg.norm(emb, axis=1, keepdims=True)
    np.save(folder / "embeddings.npy", emb.astype(np.float32))
    pd.DataFrame({"id": papers["id"], "cluster_id": [0, 0, 1, 1, 2, 2]}).to_csv(
        folder / "paper_clusters.csv", index=False)
    pd.DataFrame({"cluster_id": [0, 1, 2], "papers": [2, 2, 2],
                  "top_10_words": ["speech, audio", "network, node", "image, pixel"]}).to_csv(
        folder / "cluster_summary.csv", index=False)


@pytest.fixture()
def client(tmp_path, monkeypatch):
    make_files(tmp_path)
    monkeypatch.setenv("PAPERFINDER_DATA", str(tmp_path))
    monkeypatch.setattr("engine._load_model", lambda: FakeModel())
    with TestClient(create_app(Engine.from_files())) as c:
        yield c


def test_helpers():
    assert tokenize("Café-based Models 2020!") == ["cafe", "based", "models"]
    assert parse_authors("['X', 'Y']") == ["X", "Y"]
    assert parse_authors(None) == []


@pytest.mark.parametrize("method", ["hybrid", "semantic", "bm25", "tfidf"])
def test_search_methods(client, method):
    body = client.get("/api/search", params={"q": "speech", "method": method}).json()
    assert body["results"][0]["cluster_id"] == 0


def test_shape_matches_mock_js(client):
    paper = client.get("/api/papers/p0").json()
    assert set(paper) == {"id", "title", "authors", "year", "venue", "citations",
                          "abstract", "cluster_id", "similar_ids"}
    assert paper["authors"] == ["A. One", "B. Two"] and "p0" not in paper["similar_ids"]
    assert set(client.get("/api/clusters").json()[0]) == {"id", "label", "top_words", "paper_count", "paper_ids"}


def test_filters(client):
    get = lambda **p: client.get("/api/search", params={"q": "network", **p}).json()["results"]
    assert {r["cluster_id"] for r in get(cluster=1)} == {1}
    assert all(2010 <= r["year"] <= 2015 for r in get(year_min=2010, year_max=2015))
    assert {r["venue"] for r in get(venue="sensors")} == {"Sensors"}
    assert get(venue="nowhere") == []


def test_cluster_venues_similar_compare(client):
    top = client.get("/api/clusters/0/papers").json()
    assert top["total"] == 2 and top["results"][0]["id"] == "p1"      # most cited first
    assert client.get("/api/venues").json()[0]["count"] == 2
    assert len(client.get("/api/papers/p0/similar", params={"top_k": 3}).json()) == 3
    assert client.get("/api/compare", params={"q": "image"}).json()["bm25"]["p_at_5"] is None


def test_errors(client):
    assert client.get("/api/papers/nope").status_code == 404
    assert client.get("/api/clusters/99/papers").status_code == 404
    assert client.get("/api/search", params={"q": "   "}).status_code == 422
    assert client.get("/api/search", params={"q": "x", "method": "magic"}).status_code == 422
