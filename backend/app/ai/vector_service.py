from functools import lru_cache
import numpy as np

from app.core.config import get_settings


class VectorService:
    """In-memory vector store that mimics chromadb interface without requiring chromadb."""
    
    def __init__(self) -> None:
        settings = get_settings()
        # In-memory storage
        self.chunks = {}  # id -> text
        self.embeddings = {}  # id -> embedding vector
        self.metadatas = {}  # id -> metadata dict
        self.ids_list = []  # List of ids in order

    @staticmethod
    def _cosine_similarity(vec1: np.ndarray, vec2: np.ndarray) -> float:
        """Calculate cosine similarity between two vectors."""
        dot_product = np.dot(vec1, vec2)
        norm1 = np.linalg.norm(vec1)
        norm2 = np.linalg.norm(vec2)
        if norm1 == 0 or norm2 == 0:
            return 0.0
        return dot_product / (norm1 * norm2)

    def add_chunks(
        self,
        chunk_ids: list[str],
        texts: list[str],
        embeddings: list[list[float]],
        metadatas: list[dict[str, str]],
    ) -> None:
        """Add chunks to the vector store."""
        for chunk_id, text, embedding, metadata in zip(chunk_ids, texts, embeddings, metadatas):
            self.chunks[chunk_id] = text
            self.embeddings[chunk_id] = np.array(embedding, dtype=np.float32)
            self.metadatas[chunk_id] = metadata
            if chunk_id not in self.ids_list:
                self.ids_list.append(chunk_id)

    def search(self, query_embedding: list[float], top_k: int = 5) -> dict:
        """Search for similar chunks using cosine similarity."""
        if not self.ids_list:
            return {"ids": [[]], "documents": [[]], "distances": [[]], "metadatas": [[]]}
        
        query_vec = np.array(query_embedding, dtype=np.float32)
        
        # Calculate cosine similarity with all stored embeddings
        similarities = []
        for chunk_id in self.ids_list:
            sim = self._cosine_similarity(query_vec, self.embeddings[chunk_id])
            similarities.append(sim)
        
        similarities = np.array(similarities)
        
        # Get top_k results (sorted by similarity descending)
        top_indices = np.argsort(-similarities)[:top_k]
        
        result_ids = [self.ids_list[i] for i in top_indices]
        result_docs = [self.chunks[chunk_id] for chunk_id in result_ids]
        result_distances = [1 - similarities[i] for i in top_indices]  # Convert similarity to distance
        result_metadatas = [self.metadatas[chunk_id] for chunk_id in result_ids]
        
        return {
            "ids": [result_ids],
            "documents": [result_docs],
            "distances": [result_distances],
            "metadatas": [result_metadatas]
        }

    def delete_by_source(self, source: str) -> None:
        """Delete chunks with matching source metadata."""
        ids_to_delete = [
            chunk_id for chunk_id in self.ids_list
            if self.metadatas[chunk_id].get("source") == source
        ]
        
        for chunk_id in ids_to_delete:
            del self.chunks[chunk_id]
            del self.embeddings[chunk_id]
            del self.metadatas[chunk_id]
            self.ids_list.remove(chunk_id)

    def has_document(self, document_id: int) -> bool:
        """Return True if any chunk metadata matches the given document_id."""
        doc_id_str = str(document_id)
        return any(self.metadatas[cid].get("document_id") == doc_id_str for cid in self.ids_list)


@lru_cache
def get_vector_service() -> VectorService:
    return VectorService()
