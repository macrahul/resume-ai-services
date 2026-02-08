from fastapi import FastAPI, HTTPException
from app.schemas import EmbedRequest, EmbedResponse
from app.model import EmbeddingModel
from app.cache import get_cached_embedding, set_cached_embedding

app = FastAPI(
    title="Embedding Service",
    version="1.0.0"
)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/embed", response_model=EmbedResponse)
def embed(req: EmbedRequest):
    text = req.text.strip()
    if not text:
        raise HTTPException(status_code=400, detail="Text cannot be empty")

    # 1️⃣ Check cache
    cached = get_cached_embedding(text)
    if cached:
        return EmbedResponse(
            embedding=cached,
            dim=len(cached),
            model="all-MiniLM-L6-v2"
        )

    # 2️⃣ Generate embedding
    model = EmbeddingModel.get_model()
    vector = model.encode(text).tolist()

    # 3️⃣ Cache result
    set_cached_embedding(text, vector)

    return EmbedResponse(
        embedding=vector,
        dim=len(vector),
        model="all-MiniLM-L6-v2"
    )
