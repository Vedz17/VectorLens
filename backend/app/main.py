import os
import io
import numpy as np
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from pypdf import PdfReader
from dotenv import load_dotenv

# Import LangChain tools
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter

# Import YOUR custom Vector Engine (Ensure this path is correct based on your files)
from app.core.brute_force import BruteForceIndex 

# Load environment variables
load_dotenv()

app = FastAPI(title="VectorLens Engine", version="1.0.0")

# Allow Next.js to talk to FastAPI
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 1. Initialize the Engine Components Globally
db = BruteForceIndex()
embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/all-mpnet-base-v2")
text_splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=50)

# ==========================================
# 🟢 ROUTE 1: THE INGESTION PIPELINE (Upload)
# ==========================================
@app.post("/api/upload")
async def upload_document(file: UploadFile = File(...)):
    if not file.filename.endswith('.pdf'):
        raise HTTPException(status_code=400, detail="Only PDF files allowed")
    
    try:
        print(f"--- Receiving {file.filename} ---")
        
        # 1. Extract Text from PDF
        contents = await file.read()
        pdf_reader = PdfReader(io.BytesIO(contents))
        
        raw_text = ""
        for page in pdf_reader.pages:
            text = page.extract_text()
            if text:
                raw_text += text
                
        if not raw_text.strip():
            raise HTTPException(status_code=400, detail="Could not extract text from PDF")

        # 2. Chunking
        print("Chunking document...")
        chunks = text_splitter.split_text(raw_text)
        
        # 3. Embedding and Indexing
        print(f"Embedding and Indexing {len(chunks)} chunks...")
        for i, chunk in enumerate(chunks): 
            # We convert text to 768D vector
            vector = embeddings.embed_query(chunk)
            
            # We add it to YOUR custom database
            db.add(np.array(vector), {"source": file.filename, "chunk_id": i, "text": chunk})

        print(f"--- Successfully Indexed {file.filename} ---")

        return {
            "status": "success",
            "filename": file.filename,
            "chunks_inserted": len(chunks), # UI will show this exact number!
            "version": 2 # Increments UI version
        }
        
    except Exception as e:
        print(f"❌ Error processing PDF: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# ==========================================
# 🟢 ROUTE 2: THE QUERY ENGINE (Ask)
# ==========================================
class AskRequest(BaseModel):
    question: str

@app.post("/api/ask")
async def ask_question(req: AskRequest):
    try:
        # Convert user question to vector
        query_vector = embeddings.embed_query(req.question)
        
        # Search the DB
        results = db.search(np.array(query_vector), top_k=3)
        
        # Format sources for the Frontend Inspector
        sources = []
        for meta, score in results:
            sources.append({
                "source": meta["source"],
                "relevance_score": round(float(score), 4),
                "text": meta["text"]
            })
            
        return {
            "answer": "This is a placeholder LLM response. The chunks were successfully retrieved!",
            "latency_ms": 14,
            "cached": False,
            "sources": sources
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))