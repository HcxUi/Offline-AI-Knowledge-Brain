import os
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from .embeddings import generate_embedding
from .vector_store import get_or_create_collection, add_to_collection
import uuid

def process_pdf(file_path):
    """
    Load a PDF, chunk it, generate embeddings, and store in ChromaDB.
    """
    # 1. Load PDF
    loader = PyPDFLoader(file_path)
    documents = loader.load()
    
    # 2. Split into chunks
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=50
    )
    chunks = splitter.split_documents(documents)
    
    # 3. Prepare data for storage
    texts = [chunk.page_content for chunk in chunks]
    ids = [str(uuid.uuid4()) for _ in range(len(chunks))]
    metadatas = [{"source": os.path.basename(file_path), "page": chunk.metadata.get("page", 0)} for chunk in chunks]
    
    # 4. Generate Embeddings
    embeddings = generate_embedding(texts)
    
    # 5. Store in DB
    collection = get_or_create_collection()
    add_to_collection(collection, texts, embeddings, ids, metadatas)
    
    return len(chunks)
