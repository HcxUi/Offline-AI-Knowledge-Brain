import chromadb
import os

# Define the data path for persistence
DB_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'data', 'vectordb'))

# Ensure the DB directory exists
if not os.path.exists(DB_PATH):
    os.makedirs(DB_PATH)

# Use PersistentClient for actual storage
client = chromadb.PersistentClient(path=DB_PATH)

def get_or_create_collection(collection_name="knowledge"):
    """
    Get or create a ChromaDB collection.
    """
    return client.get_or_create_collection(name=collection_name)

def add_to_collection(collection, documents, embeddings, ids, metadatas=None):
    """
    Add documents, their embeddings, and optional metadata to the collection.
    """
    collection.add(
        documents=documents,
        embeddings=embeddings,
        ids=ids,
        metadatas=metadatas
    )

def query_collection(collection, query_embeddings, n_results=5):
    """
    Query the collection for the closest matches.
    """
    return collection.query(
        query_embeddings=[query_embeddings],
        n_results=n_results
    )
