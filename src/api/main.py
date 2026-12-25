"""PaperFinder API.  Run from the api folder:  uvicorn main:app --reload"""

from contextlib import asynccontextmanager
from typing import Literal, Optional

from fastapi import FastAPI, HTTPException, Query, Request
from fastapi.middleware.cors import CORSMiddleware

from engine import Engine


def create_app(engine=None):
    @asynccontextmanager
    async def lifespan(app):
        app.state.engine = engine or Engine.from_files()
        yield

    app = FastAPI(title="PaperFinder API", version="1.0", lifespan=lifespan)
    app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["GET"], allow_headers=["*"])

    def get(request):
        return request.app.state.engine

    def row_or_404(eng, paper_id):
        if paper_id not in eng.row_of:
            raise HTTPException(404, "Paper not found")
        return eng.row_of[paper_id]

    def cluster_or_404(eng, cluster_id):
        for c in eng.clusters:
            if c["id"] == cluster_id:
                return c
        raise HTTPException(404, "Cluster not found")

    def clean_query(q):
        if not q.strip():
            raise HTTPException(422, "q must not be empty")
        return q.strip()

    @app.get("/api/health")
    def health(request: Request):
        eng = get(request)
        return {"status": "ok", "papers": len(eng.papers), "clusters": len(eng.clusters)}

    @app.get("/api/search")
    def search(
        request: Request,
        q: str = Query(..., max_length=500),
        method: Literal["hybrid", "semantic", "bm25", "tfidf"] = "hybrid",
        top_k: int = Query(10, ge=1, le=50),
        year_min: Optional[int] = None,
        year_max: Optional[int] = None,
        venue: Optional[str] = None,
        cluster: Optional[int] = None,
    ):
        q = clean_query(q)
        results = get(request).search(q, method, top_k, year_min=year_min, year_max=year_max,
                                      venue=venue, cluster=cluster)
        return {"query": q, "method": method, "count": len(results), "results": results}

    @app.get("/api/papers/{paper_id}")
    def paper(request: Request, paper_id: str):
        eng = get(request)
        return eng.paper(row_or_404(eng, paper_id))

    @app.get("/api/papers/{paper_id}/similar")
    def similar(request: Request, paper_id: str, top_k: int = Query(5, ge=1, le=20)):
        eng = get(request)
        rows = eng.similar_rows(row_or_404(eng, paper_id), top_k)
        return [eng.paper(i, score) for i, score in rows]

    @app.get("/api/clusters")
    def clusters(request: Request):
        return get(request).clusters

    @app.get("/api/clusters/{cluster_id}/papers")
    def cluster_papers(request: Request, cluster_id: int,
                       limit: int = Query(12, ge=1, le=50), offset: int = Query(0, ge=0)):
        eng = get(request)
        cluster = cluster_or_404(eng, cluster_id)
        members = eng.papers[eng.papers["cluster_id"] == cluster_id]
        rows = members.sort_values("n_citation", ascending=False, kind="stable").index[offset:offset + limit]
        return {"cluster": cluster, "total": len(members), "results": [eng.paper(i) for i in rows]}

    @app.get("/api/venues")
    def venues(request: Request, limit: int = Query(30, ge=1, le=200)):
        counts = get(request).papers["venue"].value_counts()
        counts = counts[counts.index != "Unknown"].head(limit)
        return [{"venue": v, "count": int(n)} for v, n in counts.items()]

    @app.get("/api/compare")
    def compare(request: Request, q: str = Query(..., max_length=500)):
        q = clean_query(q)
        eng = get(request)
        # P@5 and MRR need human relevance judgments, so a live query has none
        return {"query": q, **{
            m: {"p_at_5": None, "mrr": None, "papers": eng.search(q, m, 5)}
            for m in ("semantic", "tfidf", "bm25")
        }}

    return app


app = create_app()
