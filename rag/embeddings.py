"""
Embedding generation using Google Gemini
"""
from google import genai
from google.genai import types
from typing import List, Dict
import config


class EmbeddingGenerator:
    """Generate embeddings using Google's Gemini embedding model"""
    
    def __init__(self, api_key: str = None):
        """
        Initialize the embedding generator
        
        Args:
            api_key: Google API key (uses config if not provided)
        """
        self.api_key = api_key or config.GOOGLE_API_KEY
        if not self.api_key:
            raise ValueError("Google API key is required. Set GOOGLE_API_KEY in .env file")
        
        self.client = genai.Client(api_key=self.api_key)
        self.model = "models/text-embedding-004"
    
    def generate_embedding(self, text: str) -> List[float]:
        """
        Generate embedding for a single text
        
        Args:
            text: Input text
            
        Returns:
            Embedding vector
        """
        try:
            result = self.client.models.embed_content(
                model=self.model,
                contents=text
            )
            return result.embeddings[0].values
        except Exception as e:
            raise Exception(f"Failed to generate embedding: {str(e)}")
    
    def generate_embeddings_batch(self, texts: List[str]) -> List[List[float]]:
        """
        Generate embeddings for multiple texts
        
        Args:
            texts: List of input texts
            
        Returns:
            List of embedding vectors
        """
        embeddings = []
        for text in texts:
            embedding = self.generate_embedding(text)
            embeddings.append(embedding)
        return embeddings
    
    def generate_query_embedding(self, query: str) -> List[float]:
        """
        Generate embedding for a query (optimized for retrieval)
        
        Args:
            query: Search query
            
        Returns:
            Query embedding vector
        """
        try:
            result = self.client.models.embed_content(
                model=self.model,
                contents=query
            )
            return result.embeddings[0].values
        except Exception as e:
            raise Exception(f"Failed to generate query embedding: {str(e)}")
    
    def embed_chunks(self, chunks: List[Dict]) -> List[Dict]:
        """
        Add embeddings to chunk dictionaries
        
        Args:
            chunks: List of chunk dictionaries
            
        Returns:
            Chunks with embeddings added
        """
        for chunk in chunks:
            chunk['embedding'] = self.generate_embedding(chunk['text'])
        return chunks
