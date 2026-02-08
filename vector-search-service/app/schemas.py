from pydantic import BaseModel
from typing import List, Dict


class AddVectorRequest(BaseModel):
    vector: List[float]
    metadata: Dict


class SearchRequest(BaseModel):
    vector: List[float]
    top_k: int = 5


class SearchResult(BaseModel):
    score: float
    metadata: Dict
