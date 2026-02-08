import faiss
import numpy as np
import os
import pickle
from threading import Lock


class FaissVectorStore:
    def __init__(self, dim: int, index_path: str):
        self.dim = dim
        self.index_path = index_path
        self.meta_path = index_path + ".meta"
        self.lock = Lock()

        if os.path.exists(index_path):
            self.index = faiss.read_index(index_path)
            with open(self.meta_path, "rb") as f:
                self.metadata = pickle.load(f)
        else:
            self.index = faiss.IndexFlatIP(dim)
            self.metadata = []

    # -------------------------------------------------
    # Add vector
    # -------------------------------------------------
    def add(self, vector, meta):
        with self.lock:
            v = np.array([vector]).astype("float32")
            faiss.normalize_L2(v)

            self.index.add(v)
            self.metadata.append(meta)

            faiss.write_index(self.index, self.index_path)
            with open(self.meta_path, "wb") as f:
                pickle.dump(self.metadata, f)

    # -------------------------------------------------
    # Search (LATEST RESUME PER CANDIDATE)
    # -------------------------------------------------
    def search(self, vector, top_k):
        """
        Returns only the latest resume per candidate_id
        """
        with self.lock:
            v = np.array([vector]).astype("float32")
            faiss.normalize_L2(v)

            # Over-fetch to allow deduplication
            scores, indices = self.index.search(v, top_k * 3)

            latest_per_candidate = {}

            for score, idx in zip(scores[0], indices[0]):
                if idx == -1:
                    continue

                meta = self.metadata[idx]
                candidate_id = meta.get("candidate_id")
                version = meta.get("resume_version", 0)

                if candidate_id not in latest_per_candidate:
                    latest_per_candidate[candidate_id] = {
                        "score": float(score),
                        "metadata": meta
                    }
                else:
                    existing_version = latest_per_candidate[candidate_id]["metadata"].get(
                        "resume_version", 0
                    )
                    if version > existing_version:
                        latest_per_candidate[candidate_id] = {
                            "score": float(score),
                            "metadata": meta
                        }

            # Sort by score and return top_k
            results = sorted(
                latest_per_candidate.values(),
                key=lambda x: x["score"],
                reverse=True
            )

            return results[:top_k]
