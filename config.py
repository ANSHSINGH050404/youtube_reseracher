"""
Configuration settings for YouTube RAG system
"""
import os
from dotenv import load_dotenv

load_dotenv()

# API Keys
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")

# Chunking Configuration
CHUNK_SIZE = 1000  # Characters per chunk
CHUNK_OVERLAP = 200  # Overlap between chunks

# Embedding Configuration
EMBEDDING_MODEL = "models/embedding-001"

# LLM Configuration
LLM_MODEL = "gemini-pro"
TEMPERATURE = 0.3
MAX_OUTPUT_TOKENS = 2048

# Vector DB Configuration
COLLECTION_NAME = "youtube_transcripts"
PERSIST_DIRECTORY = "./chroma_db"

# Retrieval Configuration
TOP_K_RESULTS = 5  # Number of relevant chunks to retrieve
