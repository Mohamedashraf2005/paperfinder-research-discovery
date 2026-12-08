"""Evaluate Semantic Search on 4 test queries.

Prints the top 5 results per query and a blank 1/0 judging sheet.
"""

import argparse

from semantic_search import load_papers, load_embeddings, search_semantic, _load_model


TEST_QUERIES = [
    "machine learning in healthcare",
    "deep learning for medical image analysis",
    "climate change and environmental pollution",
    "wireless sensor networks and environmental monitoring",
]


BASELINE_P_AT_5 = {
    "machine learning in healthcare": 0.40,
    "deep learning for medical image analysis": 1.00,
    "climate change and environmental pollution": 1.00,
    "wireless sensor networks and environmental monitoring": 0.80,
}

def main():
    ap = argparse.ArgumentParser(description="Evaluate semantic search on 4 test queries")
    ap.add_argument("--data", default="dblp_100k_preprocessed.parquet")
    ap.add_argument("--embeddings", default="embeddings.npy")
    ap.add_argument("--limit", type=int, default=None,
                    help="Must match the --limit used when building these embeddings")
    ap.add_argument("--top_k", type=int, default=5)
    args = ap.parse_args()

    papers = load_papers(args.data)
    if args.limit:
        papers = papers.head(args.limit)
    emb = load_embeddings(args.embeddings)
    if len(emb) != len(papers):
        print(f"WARNING: embeddings has {len(emb)} rows but papers has {len(papers)} "
              f"— rebuild with the same --limit, or the ranks will be wrong.")
    model = _load_model()
    by_id = papers.set_index("paper_id") if "paper_id" in papers.columns else None

    print(f"Searching {len(papers)} papers | Baseline: avg P@5 = 0.80, MRR = 0.833\n")
    for q in TEST_QUERIES:
        print("=" * 70)
        print(f"Query: {q}   (Baseline P@5: {BASELINE_P_AT_5[q]:.2f})")
        print("=" * 70)
        results = search_semantic(q, papers, emb, model=model, top_k=args.top_k)
        for rank, r in enumerate(results, start=1):
            abstract = ""
            if by_id is not None and str(r["paper_id"]) in by_id.index:
                abstract = str(by_id.loc[str(r["paper_id"])].get("abstract", "") or "")
            print(f"\n#{rank}  score {r['score']:.3f}  [{r.get('year')}] {r['title']}")
            if r.get("venue"):
                print(f"     venue: {r['venue']}")
            if abstract:
                print(f"     abstract: {abstract[:220]}{'...' if len(abstract) > 220 else ''}")
        print(f"\nJudge it (1 = relevant, 0 = not):  {q}  ->  _ _ _ _ _   "
              f"P@5 = __ / 5")
    print("\n" + "=" * 70)
    print("Then: avg P@5 = mean of the 4 P@5s | MRR = mean of 1/(rank of first 1).")
    print("Beat 0.80 / 0.833 on the FULL embeddings to beat Baseline.")
    print("On a --limit 1000 run, only check that results look on-topic.")

if __name__ == "__main__":
    main()
