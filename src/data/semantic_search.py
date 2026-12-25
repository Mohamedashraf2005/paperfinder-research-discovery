"""Semantic Search module.

Uses all-MiniLM-L6-v2 (384-dim) to encode papers and rank them by cosine similarity.
"""

import argparse
import os
import sys

import numpy as np
import pandas as pd

MODEL_NAME = "all-MiniLM-L6-v2"

def _load_model(model_name=MODEL_NAME):
    from sentence_transformers import SentenceTransformer

    return SentenceTransformer(model_name)

def paper_text(row):
    for col in ("semantic_text", "clean_text"):
        text = str(row.get(col, "") or "").strip()
        if text and text.lower() != "nan":
            return text
    title = str(row.get("title", "") or "").strip()
    abstract = str(row.get("abstract", "") or "").strip()
    return f"{title}. {abstract}".strip()

def load_papers(path):
    if str(path).lower().endswith(".parquet"):
        try:
            papers = pd.read_parquet(path)
        except ImportError as exc:
            raise ImportError(
                "reading .parquet needs pyarrow: pip install pyarrow"
            ) from exc
    else:
        papers = pd.read_csv(path)
    if "paper_id" not in papers.columns and "id" in papers.columns:
        papers = papers.rename(columns={"id": "paper_id"})
    if "paper_id" in papers.columns:
        papers["paper_id"] = papers["paper_id"].astype(str)
    text_cols = ("semantic_text", "clean_text", "abstract")
    if not any(c in papers.columns for c in text_cols):
        raise ValueError(
            "input must have semantic_text, clean_text or abstract column; "
            f"got: {list(papers.columns)}"
        )
    return papers

def build_embeddings(papers, model=None, batch_size=32, limit=None):
    if model is None:
        model = _load_model()
    texts = [paper_text(r) for _, r in papers.iterrows()]
    if limit:
        texts = texts[:limit]
    embeddings = model.encode(
        texts, batch_size=batch_size, show_progress_bar=True,
        convert_to_numpy=True, normalize_embeddings=True,
    )
    return np.asarray(embeddings, dtype=np.float32)

def save_embeddings(embeddings, path):
    np.save(path, embeddings)

def load_embeddings(path):
    return np.load(path)

def search_semantic(query, papers, embeddings, model=None, top_k=10):
    if model is None:
        model = _load_model()
    q_emb = model.encode(
        [query], convert_to_numpy=True, normalize_embeddings=True
    )[0].astype(np.float32)
    scores = embeddings @ q_emb
    top_idx = np.argsort(-scores)[:top_k]
    results = []
    for i in top_idx:
        row = papers.iloc[int(i)]
        results.append({
            "paper_id": row.get("paper_id"),
            "title": row.get("title"),
            "authors": row.get("authors"),
            "year": row.get("year"),
            "venue": row.get("venue"),
            "category": row.get("category"),
            "doi": row.get("doi"),
            "url": row.get("url"),
            "score": float(scores[int(i)]),
        })
    return results

def recommend_similar(paper_id, papers, embeddings, top_k=5):
    if "paper_id" not in papers.columns:
        raise ValueError("papers has no paper_id column (expected id renamed on load)")
    ids = papers["paper_id"].astype(str).tolist()
    if str(paper_id) not in ids:
        raise ValueError(f"paper_id {paper_id} not found")
    i = ids.index(str(paper_id))
    scores = embeddings @ embeddings[i]
    scores[i] = -1.0
    top_idx = np.argsort(-scores)[:top_k]
    return [
        {"paper_id": papers.iloc[int(j)].get("paper_id"),
         "title": papers.iloc[int(j)].get("title"),
         "score": float(scores[int(j)])}
        for j in top_idx
    ]

def main():
    ap = argparse.ArgumentParser(description="PaperFinder AI — Semantic Search (Member 4)")
    ap.add_argument("--data", default="papers.csv",
                    help="papers.csv, papers_demo.csv, or the data's dblp_100k_preprocessed.parquet/.csv")
    ap.add_argument("--embeddings", default="embeddings.npy")
    ap.add_argument("--build", action="store_true", help="Build and save embeddings")
    ap.add_argument("--limit", type=int, default=None, help="Only encode first N papers (for testing)")
    ap.add_argument("--query", default=None)
    ap.add_argument("--top_k", type=int, default=10)
    ap.add_argument("--model", default=MODEL_NAME)
    args = ap.parse_args()

    papers = load_papers(args.data)
    if args.limit:
        papers = papers.head(args.limit)

    if args.build:
        model = _load_model(args.model)
        emb = build_embeddings(papers, model=model)
        save_embeddings(emb, args.embeddings)
        print(f"Saved {emb.shape[0]} embeddings ({emb.shape[1]}-dim) to {args.embeddings}")
        if not args.query:
            return

    if args.query:
        if not os.path.exists(args.embeddings):
            print(f"Embeddings file not found: {args.embeddings}. Run with --build first.", file=sys.stderr)
            sys.exit(1)
        emb = load_embeddings(args.embeddings)
        if len(emb) != len(papers):
            print(f"Warning: embeddings has {len(emb)} rows but papers has {len(papers)} — rebuild with the same data.", file=sys.stderr)
        model = _load_model(args.model)
        for r in search_semantic(args.query, papers, emb, model=model, top_k=args.top_k):
            print(f"{r['score']:.3f}  [{r.get('year')}] {r['title']}")

    if not args.build and not args.query:
        ap.print_help()

if __name__ == "__main__":
    main()
