import os
from langchain_groq import ChatGroq
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_core.prompts import PromptTemplate
import numpy as np
from app.services.reranker import rerank_documents
from app.services.rewriter import rewrite_query

# Import your global database instance
from app.main import db

# Initialize our AI models
embeddings = GoogleGenerativeAIEmbeddings(model="models/text-embedding-004")
llm = ChatGroq(model="llama3-8b-8192", temperature=0.2)

# The Prompt that forces the AI to only use your PDF data
prompt_template = PromptTemplate(
    input_variables=["context", "question"],
    template="""
    You are an expert analytical assistant. Use ONLY the following retrieved context to answer the question. 
    If the answer is not in the context, say "I cannot answer this based on the provided documents."
    Do not use outside knowledge.

    Context:
    {context}

    Question:
    {question}

    Answer:
    """
)

async def generate_rag_answer(question: str) -> dict:
    """
    The Ultimate RAG Pipeline: Rewrite -> Embed -> Retrieve -> Re-rank -> Generate
    """
    # 1. PRE-PROCESSING: Rewrite the user's query
    optimized_query = await rewrite_query(question)
    print(f"User asked: '{question}' | Rewritten to: '{optimized_query}'")

    # 2. Embed the OPTIMIZED query, not the messy raw one
    query_vector = embeddings.embed_query(optimized_query)
    
    # 3. STAGE 1: Broad Retrieval (Top 15)
    initial_results = db.search(np.array(query_vector), top_k=15)
    
    if not initial_results:
        return {"answer": "No relevant documents found in the database.", "sources": []}

    # 4. STAGE 2: Precision Re-ranking (Top 3)
    # We compare the chunks against the optimized query for maximum accuracy
    final_results = rerank_documents(optimized_query, initial_results, top_k=3)

    # 5. Format Context
    context_text = "\n\n".join([item[0]["text"] for item in final_results])
    sources = [{
        "source": item[0]["source"], 
        "relevance_score": item[0]["rerank_score"] 
    } for item in final_results]

    # 6. Generate Final Answer
    chain = prompt_template | llm
    
    # Notice: We feed the AI the RAW question so it sounds natural to the user,
    # but we give it the context found using the OPTIMIZED query.
    ai_response = await chain.ainvoke({"context": context_text, "question": question})
    
    return {
        "answer": ai_response.content,
        "sources": sources,
        "optimized_query_used": optimized_query # Good to return this for the frontend UI!
    }