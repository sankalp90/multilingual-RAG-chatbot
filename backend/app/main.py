
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from backend.src.search import RAGSearch
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(
    title="Sahakar Sahayak API",
    description="Multilingual RAG Chatbot API",
    version="1.0.0"
)

# Allow React frontend to communicate with FastAPI
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize RAG engine once
rag = RAGSearch()

# Request schema
class QueryRequest(BaseModel):
    query: str = Field(..., min_length=1)

# Response schema
class QueryResponse(BaseModel):
    answer: str

@app.get("/")
def home():
    return {
        "status": "success",
        "message": "Sahakar Sahayak API is running"
    }

@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": "Sahakar Sahayak API"
    }

@app.post("/api/chat", response_model=QueryResponse)
def chat(request: QueryRequest):
    try:
        answer = rag.search_and_summarize(
            query=request.query,
            top_k=5
        )

        return QueryResponse(answer=answer)

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error processing query: {str(e)}"
        )