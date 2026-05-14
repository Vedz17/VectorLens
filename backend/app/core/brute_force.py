import numpy as np
from typing import List, Tuple, Dict
from app.core.distances import cosine_similarity

class BruteForceIndex:
    """
    A baseline Exact Nearest Neighbor (ENN) search index.
    O(N) search time complexity. Acts as our ground truth.
    """
    
    def __init__(self):
        # We store our vectors and their associated metadata (like doc IDs) here.
        self.vectors: List[np.ndarray] = []
        self.metadata: List[Dict] = []

    def add(self, vector: np.ndarray, meta: Dict):
        """Adds a single vector and its metadata to the index."""
        self.vectors.append(vector)
        self.metadata.append(meta)

    def search(self, query_vector: np.ndarray, top_k: int = 3) -> List[Tuple[Dict, float]]:
        """
        Scans EVERY vector in the database, calculates the distance,
        and returns the top_k closest matches.
        """
        if not self.vectors:
            return []

        results = []
        
        # O(N) Loop: Compare the query against every single vector
        for i, doc_vector in enumerate(self.vectors):
            score = cosine_similarity(query_vector, doc_vector)
            results.append((self.metadata[i], score))
            
        # Sort results based on the score in descending order (highest similarity first)
        results.sort(key=lambda x: x[1], reverse=True)
        
        # Return only the top K results
        return results[:top_k]