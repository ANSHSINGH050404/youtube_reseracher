"""
Pydantic models for API request/response validation
"""
from pydantic import BaseModel, Field, HttpUrl
from typing import Optional, List, Dict, Any


class ProcessVideoRequest(BaseModel):
    """Request model for processing a video"""
    video_url: str = Field(..., description="YouTube video URL")
    chunk_size: Optional[int] = Field(None, description="Custom chunk size")
    overlap: Optional[int] = Field(None, description="Custom chunk overlap")
    
    class Config:
        json_schema_extra = {
            "example": {
                "video_url": "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
                "chunk_size": 1000,
                "overlap": 200
            }
        }


class ProcessVideoResponse(BaseModel):
    """Response model for video processing"""
    success: bool
    video_id: Optional[str] = None
    video_url: Optional[str] = None
    chunks_created: Optional[int] = None
    transcript_length: Optional[int] = None
    metadata: Optional[Dict[str, Any]] = None
    error: Optional[str] = None


class AskQuestionRequest(BaseModel):
    """Request model for asking a question"""
    question: str = Field(..., description="Question about the video")
    video_url: Optional[str] = Field(None, description="Specific video URL to search")
    video_id: Optional[str] = Field(None, description="Specific video ID to search")
    n_results: Optional[int] = Field(None, description="Number of context chunks to retrieve")
    
    class Config:
        json_schema_extra = {
            "example": {
                "question": "What is the main idea of this video?",
                "video_url": "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
                "n_results": 5
            }
        }


class AskQuestionResponse(BaseModel):
    """Response model for question answering"""
    success: bool
    answer: str
    question: str
    context_used: Optional[int] = None
    retrieval: Optional[Dict[str, Any]] = None
    error: Optional[str] = None


class SummarizeVideoRequest(BaseModel):
    """Request model for video summarization"""
    video_url: str = Field(..., description="YouTube video URL")
    
    class Config:
        json_schema_extra = {
            "example": {
                "video_url": "https://www.youtube.com/watch?v=dQw4w9WgXcQ"
            }
        }


class SummarizeVideoResponse(BaseModel):
    """Response model for video summarization"""
    success: bool
    summary: Optional[str] = None
    video_id: Optional[str] = None
    video_url: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None
    error: Optional[str] = None


class DeleteVideoRequest(BaseModel):
    """Request model for deleting a video"""
    video_url: Optional[str] = Field(None, description="YouTube video URL")
    video_id: Optional[str] = Field(None, description="YouTube video ID")
    
    class Config:
        json_schema_extra = {
            "example": {
                "video_url": "https://www.youtube.com/watch?v=dQw4w9WgXcQ"
            }
        }


class StatsResponse(BaseModel):
    """Response model for statistics"""
    collection_name: str
    total_documents: int
    persist_directory: str


class HealthResponse(BaseModel):
    """Response model for health check"""
    status: str
    message: str
    api_configured: bool
