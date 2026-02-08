from fastapi import FastAPI
from app.schemas import AddVectorRequest, SearchRequest
from app.store import FaissVectorStore

app = FastAPI(title="Vector Search Service")

store = FaissVectorStore(
    dim=384,
    index_path="data/resume.index"
)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/add")
def add_vector(req: AddVectorRequest):
    store.add(req.vector, req.metadata)
    return {"status": "added"}


@app.post("/search")
def search(req: SearchRequest):
    return store.search(req.vector, req.top_k)
