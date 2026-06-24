from sentence_transformers import SentenceTransformer

# Initialize the model globally to avoid reloading it on every call
model = SentenceTransformer('all-MiniLM-L6-v2')

def generate_embedding(text):
    """
    Convert a string or list of strings into embeddings.
    """
    return model.encode(text).tolist()
