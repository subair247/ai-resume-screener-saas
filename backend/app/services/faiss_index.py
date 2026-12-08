import faiss
import numpy as np


class FaissSearchIndex:
    def __init__(self, dimension: int = 384):
        self.dimension = dimension
        self.index = faiss.IndexFlatIP(dimension)
        self.metadata = []
        self.vectors = []

    def _normalize(self, vector: list) -> np.ndarray:
        vec_np = np.array([vector], dtype="float32")
        norm = np.linalg.norm(vec_np)
        if norm > 1e-10:
            vec_np = vec_np / norm
        return vec_np

    def add_vector(self, vector: list, meta: dict):
        vec_np = self._normalize(vector)
        candidate_id = meta.get("candidate_id")

        # Update existing entry instead of duplicating if candidate re-uploads
        if candidate_id is not None:
            for i, existing in enumerate(self.metadata):
                if existing.get("candidate_id") == candidate_id:
                    self.metadata[i] = meta
                    self.vectors[i] = vec_np[0]
                    self._rebuild_index()
                    return

        self.index.add(vec_np)
        self.metadata.append(meta)
        self.vectors.append(vec_np[0])

    def _rebuild_index(self):
        self.index = faiss.IndexFlatIP(self.dimension)
        if self.vectors:
            matrix = np.array(self.vectors, dtype="float32")
            self.index.add(matrix)

    def search(self, query_vector: list, k: int = 10):
        if self.index.ntotal == 0:
            return []

        vec_np = self._normalize(query_vector)
        k = min(k, self.index.ntotal)
        similarities, indices = self.index.search(vec_np, k)

        results = []
        for idx, sim in zip(indices[0], similarities[0]):
            if 0 <= idx < len(self.metadata):
                cosine_sim = float(np.clip(sim, 0.0, 1.0))
                results.append({
                    "meta": self.metadata[idx],
                    "similarity": cosine_sim,
                    "distance": float(1.0 - cosine_sim),
                })
        return results


faiss_db = FaissSearchIndex()