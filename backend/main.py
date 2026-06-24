from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import os
import shutil
from .ingest import process_pdf
from .query import generate_rag_answer, enhance_prompt

app = FastAPI(title="Offline AI Knowledge Brain API")

# Enable CORS for Flutter web/desktop apps
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Directory to save uploaded files (persistent)
UPLOAD_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'data', 'documents'))
if not os.path.exists(UPLOAD_DIR):
    os.makedirs(UPLOAD_DIR)

@app.on_event("startup")
async def startup_event():
    # Process any PDF files in UPLOAD_DIR that haven't been processed yet
    for filename in os.listdir(UPLOAD_DIR):
        if filename.endswith(".pdf"):
            file_path = os.path.join(UPLOAD_DIR, filename)
            marker_path = file_path + ".processed"
            if not os.path.exists(marker_path):
                print(f"Auto-processing new PDF: {filename}")
                try:
                    process_pdf(file_path)
                    with open(marker_path, "w") as f:
                        f.write("processed")
                except Exception as e:
                    print(f"Failed to process {filename} on startup: {e}")

class QuestionRequest(BaseModel):
    question: str

@app.post("/upload")
async def upload_document(file: UploadFile = File(...)):
    if not file.filename.endswith('.pdf'):
        raise HTTPException(status_code=400, detail="Only PDF files are supported.")
    
    file_path = os.path.join(UPLOAD_DIR, file.filename)
    
    # Save file to disk
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    
    # Process file for embeddings
    try:
        num_chunks = process_pdf(file_path)
        marker_path = file_path + ".processed"
        with open(marker_path, "w") as f:
            f.write("processed")
        return {"filename": file.filename, "status": "processed", "chunks": num_chunks}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to process document: {str(e)}")

@app.post("/ask")
async def ask_question(request: QuestionRequest):
    try:
        answer = generate_rag_answer(request.question)
        return {"answer": answer}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

class PromptRequest(BaseModel):
    prompt: str

@app.post("/enhance_prompt")
async def enhance_prompt_api(request: PromptRequest):
    try:
        enhanced = enhance_prompt(request.prompt)
        return {"enhanced_prompt": enhanced}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
