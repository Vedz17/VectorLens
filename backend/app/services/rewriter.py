from langchain_groq import ChatGroq
from langchain_core.prompts import PromptTemplate

# We use the 8b model for speed. It rewrites queries in ~300ms.
llm = ChatGroq(model="llama3-8b-8192", temperature=0.1)

rewrite_prompt = PromptTemplate(
    input_variables=["raw_query"],
    template="""
    You are an expert search-engine optimizer. Your job is to rewrite the user's raw query 
    into a highly specific, keyword-rich search query optimized for Vector Database retrieval.
    
    Fix typos, resolve vague pronouns if obvious, and add relevant technical synonyms.
    DO NOT answer the question. ONLY output the rewritten query.
    
    Raw Query: {raw_query}
    
    Optimized Search Query:
    """
)

async def rewrite_query(raw_query: str) -> str:
    """
    Sanitizes and expands the user's input before embedding it.
    """
    chain = rewrite_prompt | llm
    
    # We use ainvoke for asynchronous, non-blocking execution
    response = await chain.ainvoke({"raw_query": raw_query})
    
    optimized_query = response.content.strip()
    return optimized_query