from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_google_genai import GoogleGenerativeAIEmbeddings
import numpy as np

# Import your global database instance
from app.main import db 

# Initialize the model once
embedding_model = GoogleGenerativeAIEmbeddings(model="models/text-embedding-004")

async def process_and_store_pdf(file_path: str, filename: str) -> int:
    """
    Core business logic for ingesting a document.
    Returns the number of chunks successfully inserted.
    """
    # 1. Load
    loader = PyPDFLoader(file_path)
    documents = loader.load()
    full_text = " ".join([doc.page_content for doc in documents])

    # 2. Chunk
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
    chunks = text_splitter.split_text(full_text)
    
    # 3. Embed
    vectors = embedding_model.embed_documents(chunks)

    # 4. Store
    for i, vector in enumerate(vectors):
        meta = {
            "source": filename,
            "chunk_index": i,
            "text": chunks[i]
        }
        db.add(np.array(vector), meta)

    return len(chunks)