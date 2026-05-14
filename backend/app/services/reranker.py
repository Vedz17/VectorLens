from sentence_transformers import CrossEncoder

# Load a lightning-fast, highly accurate Cross-Encoder model from MS-MARCO 
# (The dataset Microsoft uses to train Bing search algorithms)
print("Loading Reranker Model...")
reranker_model = CrossEncoder('cross-encoder/ms-marco-MiniLM-L-6-v2')

def rerank_documents(query: str, retrieved_docs: list, top_k: int = 3) -> list:
    """
    Takes a list of retrieved documents, compares them directly against the query,
    and returns the highest-scoring top_k documents.
    """
    if not retrieved_docs:
        return []

    # Create pairs of [User Query, Document Text] for the AI to compare
    pairs = [[query, doc[0]["text"]] for doc in retrieved_docs]

    # The Cross-Encoder scores how logically relevant the text is to the query
    scores = reranker_model.predict(pairs)

    # Attach the new, highly accurate scores to the original documents
    for i, doc in enumerate(retrieved_docs):
        # doc is a tuple of (meta, old_hnsw_score)
        doc[0]["rerank_score"] = float(scores[i])

    # Sort the documents based on the NEW rerank score (Descending)
    reranked_docs = sorted(retrieved_docs, key=lambda x: x[0]["rerank_score"], reverse=True)

    # Return only the absolute best ones
    return reranked_docs[:top_k]