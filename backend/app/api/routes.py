import os
import shutil
import json
import hashlib
import time
import redis.asyncio as redis
from dotenv import load_dotenv
from fastapi import APIRouter, UploadFile, File, HTTPException
from pydantic import BaseModel

# Import your modular services
from app.services.ingestion import process_and_store_pdf
from app.services.rag import generate_rag_answer

# Load environment variables
load_dotenv()

router = APIRouter()

# ==========================================
# 🧠 CLOUD REDIS CONNECTION (UPSTASH)
# ==========================================
REDIS_URL = os.getenv("UPSTASH_REDIS_URL")
redis_client = redis.from_url(REDIS_URL, decode_responses=True)

class AskRequest(BaseModel):
    question: str

# Helper function to get persistent version from Redis
async def get_dataset_version() -> int:
    version = await redis_client.get("system:dataset_version")
    return int(version) if version else 1

@router.post("/upload")
async def upload_document(file: UploadFile = File(...)):
    """Ingests a PDF and updates the PERSISTENT dataset version."""
    
    if not file.filename.endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are supported.")

    temp_file_path = f"temp_{file.filename}"
    with open(temp_file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    try:
        chunks_inserted = await process_and_store_pdf(temp_file_path, file.filename)
        
        # 🔥 FIX 1: PERSISTENT VERSIONING
        # Instead of a global Python variable, we use Redis to increment the version.
        # This survives server restarts and works across multiple server instances!
        new_version = await redis_client.incr("system:dataset_version")
        print(f"Dataset updated to v{new_version}. Old cache is mathematically unreachable.")

        return {"status": "success", "chunks_inserted": chunks_inserted, "version": new_version}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        if os.path.exists(temp_file_path):
            os.remove(temp_file_path)


@router.post("/ask")
async def ask_question(request: AskRequest):
    """Answers queries using RAG, protected by Hashed Async Redis Caching."""
    
    # 🔥 FIX 3: LATENCY TRACKING (Start Timer)
    start_time = time.perf_counter() 
    
    question = request.question.strip()
    current_version = await get_dataset_version()
    
    # 🔥 FIX 2: HASHED CACHE KEY
    # We hash the query so "What is AI?" and "what is ai?" map to the same clean MD5 string.
    hashed_query = hashlib.md5(question.lower().encode()).hexdigest()
    cache_key = f"rag:{hashed_query}:v{current_version}"

    # 1. Check Cloud Redis
    try:
        cached_result = await redis_client.get(cache_key)
        
        if cached_result:
            # 🔥 FIX 4: METRICS TRACKING (Hit)
            await redis_client.incr("metrics:cache_hits")
            
            data = json.loads(cached_result)
            data["cached"] = True
            
            # Stop timer and attach latency
            data["latency_ms"] = round((time.perf_counter() - start_time) * 1000, 2)
            print(f"✅ UPSTASH CACHE HIT! ({data['latency_ms']}ms)")
            return data
            
    except redis.ConnectionError:
        print("⚠️ Redis connection failed! Falling back to standard LLM generation...")

    print(f"❌ CACHE MISS. Running full RAG Pipeline...")
    
    # 2. If not in cache, run Generation
    try:
        # 🔥 FIX 4: METRICS TRACKING (Miss)
        try:
            await redis_client.incr("metrics:cache_misses")
        except redis.ConnectionError:
            pass # Ignore metric failure if Redis is down

        response_data = await generate_rag_answer(question)
        response_data["cached"] = False
        
        # Stop timer and attach latency before saving to cache
        response_data["latency_ms"] = round((time.perf_counter() - start_time) * 1000, 2)
        
        # 3. Save to Upstash asynchronously (TTL = 3600s)
        try:
            await redis_client.set(cache_key, json.dumps(response_data), ex=3600)
        except redis.ConnectionError:
            print("⚠️ Could not save to Redis, but returning answer anyway.")
            
        return response_data
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ==========================================
# 🚀 THE INTERVIEW FLEX ENDPOINT
# ==========================================
@router.get("/metrics")
async def get_system_metrics():
    """Returns system observability metrics. Recruiters love this."""
    try:
        hits = int(await redis_client.get("metrics:cache_hits") or 0)
        misses = int(await redis_client.get("metrics:cache_misses") or 0)
        version = await get_dataset_version()
        
        total_requests = hits + misses
        hit_rate = round((hits / total_requests) * 100, 2) if total_requests > 0 else 0.0
        
        return {
            "dataset_version": version,
            "total_queries": total_requests,
            "cache_hits": hits,
            "cache_misses": misses,
            "hit_rate_percentage": f"{hit_rate}%"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail="Could not fetch metrics")