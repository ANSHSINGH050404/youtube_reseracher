"""
FastAPI application for YouTube RAG system
"""
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from api.models import (
    ProcessVideoRequest, ProcessVideoResponse,
    AskQuestionRequest, AskQuestionResponse,
    SummarizeVideoRequest, SummarizeVideoResponse,
    DeleteVideoRequest, StatsResponse, HealthResponse
)
from rag.pipeline import YouTubeRAGPipeline
import config

# Initialize FastAPI app
app = FastAPI(
    title="YouTube RAG API",
    description="Ask questions about YouTube videos using RAG (Retrieval-Augmented Generation)",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize RAG pipeline
rag_pipeline = YouTubeRAGPipeline()


@app.get("/", response_model=HealthResponse)
async def root():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "message": "YouTube RAG API is running",
        "api_configured": bool(config.GOOGLE_API_KEY)
    }


@app.get("/health", response_model=HealthResponse)
async def health_check():
    """Detailed health check"""
    return {
        "status": "healthy",
        "message": "All systems operational",
        "api_configured": bool(config.GOOGLE_API_KEY)
    }


@app.post("/process", response_model=ProcessVideoResponse)
async def process_video(request: ProcessVideoRequest):
    """
    Process a YouTube video: extract transcript, chunk, embed, and store
    
    - **video_url**: YouTube video URL
    - **chunk_size**: Optional custom chunk size (default: 1000)
    - **overlap**: Optional custom chunk overlap (default: 200)
    """
    try:
        result = rag_pipeline.process_video(
            video_url=request.video_url,
            chunk_size=request.chunk_size,
            overlap=request.overlap
        )
        
        if not result['success']:
            raise HTTPException(status_code=400, detail=result.get('error', 'Processing failed'))
        
        return result
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/ask", response_model=AskQuestionResponse)
async def ask_question(request: AskQuestionRequest):
    """
    Ask a question about a YouTube video
    
    - **question**: Your question about the video
    - **video_url**: Optional specific video URL to search (searches all videos if not provided)
    - **video_id**: Optional specific video ID to search
    - **n_results**: Number of context chunks to retrieve (default: 5)
    """
    try:
        result = rag_pipeline.ask_question(
            question=request.question,
            video_url=request.video_url,
            video_id=request.video_id,
            n_results=request.n_results
        )
        
        if not result['success']:
            raise HTTPException(status_code=400, detail=result.get('error', 'Question answering failed'))
        
        return result
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/summarize", response_model=SummarizeVideoResponse)
async def summarize_video(request: SummarizeVideoRequest):
    """
    Generate a summary of a YouTube video
    
    - **video_url**: YouTube video URL
    """
    try:
        result = rag_pipeline.summarize_video(request.video_url)
        
        if not result['success']:
            raise HTTPException(status_code=400, detail=result.get('error', 'Summarization failed'))
        
        return result
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/delete")
async def delete_video(request: DeleteVideoRequest):
    """
    Delete a video from the vector store
    
    - **video_url**: YouTube video URL (optional if video_id provided)
    - **video_id**: YouTube video ID (optional if video_url provided)
    """
    try:
        result = rag_pipeline.delete_video(
            video_url=request.video_url,
            video_id=request.video_id
        )
        
        if not result['success']:
            raise HTTPException(status_code=400, detail=result.get('error', 'Deletion failed'))
        
        return result
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/stats", response_model=StatsResponse)
async def get_stats():
    """Get statistics about the vector store"""
    try:
        return rag_pipeline.get_stats()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
