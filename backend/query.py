import ollama
from .embeddings import generate_embedding
from .vector_store import get_or_create_collection, query_collection
def enhance_prompt(user_prompt):
    import os
    import requests
    OPENROUTER_API_KEY = os.environ.get("OPENROUTER_API_KEY", "")
    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "HTTP-Referer": "http://localhost:8000",
        "X-Title": "Offline AI Knowledge Brain",
        "Content-Type": "application/json"
    }
    data = {
        "model": "meta-llama/llama-3.1-8b-instruct:free",
        "messages": [
            {"role": "system", "content": "You are a prompt engineering assistant. Your task is to take the user's short or vague prompt and enhance it into a clear, detailed, and highly effective prompt. Return ONLY the enhanced prompt, without any extra commentary."},
            {"role": "user", "content": user_prompt}
        ]
    }
    
    try:
        response = requests.post(
            "https://openrouter.ai/api/v1/chat/completions", 
            headers=headers, 
            json=data
        )
        response.raise_for_status()
        return response.json()['choices'][0]['message']['content'].strip()
    except Exception as e:
        return user_prompt # Fallback to original prompt if error occurs

def generate_rag_answer(question):
    """
    1. Embed query
    2. Retrieve relevant chunks from PDF documents
    3. Generate response using OpenRouter (Primary) or Ollama (Fallback)
    """
    # 1. Embed query
    query_vector = generate_embedding(question)
    
    # 2. Search Vector DB for relevant PDF context
    collection = get_or_create_collection()
    results = query_collection(collection, query_vector, n_results=5)
    
    # Extract context
    if not results['documents'] or not results['documents'][0]:
        context = "No relevant information found in the uploaded documents."
    else:
        context = "\n\n".join(results['documents'][0])
    
    # 3. Construct the prompt
    prompt = f"""
You are a highly capable AI assistant. 
Your task is to answer the user's question by combining information from the provided PDF document context and your own extensive knowledge.

Guidelines:
1. If the PDF context contains relevant information, prioritize it.
2. If the PDF context is insufficient or missing, use your general knowledge to provide a complete answer.
3. Be clear, concise, and helpful.

PDF Context:
{context}

User Question:
{question}
"""

    import os
    OPENROUTER_API_KEY = os.environ.get("OPENROUTER_API_KEY", "")
    
    # Attempt to use OpenRouter (Cloud-based, High Quality)
    try:
        import requests
        headers = {
            "Authorization": f"Bearer {OPENROUTER_API_KEY}",
            "HTTP-Referer": "http://localhost:8000",
            "X-Title": "Offline AI Knowledge Brain",
            "Content-Type": "application/json"
        }
        data = {
            "model": "meta-llama/llama-3.1-8b-instruct:free",
            "messages": [
                {"role": "system", "content": "You are a helpful AI assistant that combines document context with general knowledge."},
                {"role": "user", "content": prompt}
            ]
        }
        
        response = requests.post(
            "https://openrouter.ai/api/v1/chat/completions", 
            headers=headers, 
            json=data,
            timeout=15
        )
        response.raise_for_status()
        return response.json()['choices'][0]['message']['content']
        
    except Exception as e:
        print(f"OpenRouter failed, falling back to local Ollama. Error: {e}")
        # Fallback to Ollama (Local, Offline)
        try:
            import ollama
            # Use a lightweight model for speed
            response = ollama.chat(
                model="qwen2:0.5b",
                messages=[
                    {"role": "system", "content": "You are a helpful AI assistant. Answer the user by combining PDF context and your knowledge."},
                    {"role": "user", "content": prompt}
                ]
            )
            return response['message']['content']
        except Exception as ollama_error:
            return f"Error: Both OpenRouter and Ollama failed. OpenRouter: {str(e)}. Ollama: {str(ollama_error)}"

