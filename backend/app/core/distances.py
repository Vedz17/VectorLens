import numpy as np

def cosine_similarity(vec_a: np.ndarray, vec_b: np.ndarray) -> float:
    """
    Calculates the cosine similarity between two vectors.
    Returns a value between -1 and 1 (1 means exactly the same).
    """
    # 1. Calculate the dot product
    dot_product = np.dot(vec_a, vec_b)
    
    # 2. Calculate the magnitude (Euclidean norm) of both vectors
    norm_a = np.linalg.norm(vec_a)
    norm_b = np.linalg.norm(vec_b)
    
    # 3. Handle edge case: prevent division by zero
    if norm_a == 0 or norm_b == 0:
        return 0.0
        
    return float(dot_product / (norm_a * norm_b))