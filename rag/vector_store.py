"""
Vector database operations using ChromaDB
"""
import chromadb
from chromadb.config import Settings
from typing import List, Dict, Optional
import config
import uuid


class VectorStore:
    """Manage vector storage and retrieval using ChromaDB"""
    
    def __init__(self, persist_directory: str = None, collection_name: str = None):
        """
        Initialize ChromaDB vector store
        
        Args:
            persist_directory: Directory to persist the database
            collection_name: Name of the collection
        """
        self.persist_directory = persist_directory or config.PERSIST_DIRECTORY
        self.collection_name = collection_name or config.COLLECTION_NAME
        
        # Initialize ChromaDB client
        self.client = chromadb.PersistentClient(
            path=self.persist_directory,
            settings=Settings(
                anonymized_telemetry=False,
                allow_reset=True
            )
        )
        
        # Get or create collection
        self.collection = self.client.get_or_create_collection(
            name=self.collection_name,
            metadata={"description": "YouTube transcript embeddings"}
        )
    
    def add_documents(
        self, 
        texts: List[str], 
        embeddings: List[List[float]], 
        metadatas: List[Dict],
        ids: Optional[List[str]] = None
    ) -> None:
        """
        Add documents to the vector store
        
        Args:
            texts: List of text chunks
            embeddings: List of embedding vectors
            metadatas: List of metadata dictionaries
            ids: Optional list of document IDs
        """
        if not ids:
            ids = [str(uuid.uuid4()) for _ in range(len(texts))]
        
        self.collection.add(
            documents=texts,
            embeddings=embeddings,
            metadatas=metadatas,
            ids=ids
        )
    
    def add_chunks(self, chunks: List[Dict], video_metadata: Dict) -> None:
        """
        Add chunks with embeddings to the vector store
        
        Args:
            chunks: List of chunk dictionaries with embeddings
            video_metadata: Metadata about the video
        """
        texts = []
        embeddings = []
        metadatas = []
        ids = []
        
        for chunk in chunks:
            texts.append(chunk['text'])
            embeddings.append(chunk['embedding'])
            
            # Combine chunk metadata with video metadata
            metadata = {
                'video_id': video_metadata['video_id'],
                'video_url': video_metadata['video_url'],
                'chunk_id': chunk['chunk_id'],
                'start_char': chunk.get('start_char', 0),
                'end_char': chunk.get('end_char', 0),
            }
            metadatas.append(metadata)
            
            # Create unique ID
            doc_id = f"{video_metadata['video_id']}_chunk_{chunk['chunk_id']}"
            ids.append(doc_id)
        
        self.add_documents(texts, embeddings, metadatas, ids)
    
    def search(
        self, 
        query_embedding: List[float], 
        n_results: int = None,
        filter_metadata: Optional[Dict] = None
    ) -> Dict:
        """
        Search for similar documents
        
        Args:
            query_embedding: Query embedding vector
            n_results: Number of results to return
            filter_metadata: Optional metadata filter
            
        Returns:
            Search results with documents, distances, and metadata
        """
        n_results = n_results or config.TOP_K_RESULTS
        
        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=n_results,
            where=filter_metadata
        )
        
        return {
            'documents': results['documents'][0] if results['documents'] else [],
            'distances': results['distances'][0] if results['distances'] else [],
            'metadatas': results['metadatas'][0] if results['metadatas'] else [],
            'ids': results['ids'][0] if results['ids'] else []
        }
    
    def search_by_video(
        self, 
        query_embedding: List[float], 
        video_id: str,
        n_results: int = None
    ) -> Dict:
        """
        Search within a specific video's transcripts
        
        Args:
            query_embedding: Query embedding vector
            video_id: YouTube video ID to search within
            n_results: Number of results to return
            
        Returns:
            Search results
        """
        return self.search(
            query_embedding=query_embedding,
            n_results=n_results,
            filter_metadata={"video_id": video_id}
        )
    
    def delete_video(self, video_id: str) -> None:
        """
        Delete all chunks for a specific video
        
        Args:
            video_id: YouTube video ID
        """
        # Get all documents for this video
        results = self.collection.get(
            where={"video_id": video_id}
        )
        
        if results['ids']:
            self.collection.delete(ids=results['ids'])
    
    def get_collection_stats(self) -> Dict:
        """
        Get statistics about the collection
        
        Returns:
            Dictionary with collection statistics
        """
        count = self.collection.count()
        return {
            'collection_name': self.collection_name,
            'total_documents': count,
            'persist_directory': self.persist_directory
        }
    
    def reset_collection(self) -> None:
        """Delete all documents in the collection"""
        self.client.delete_collection(self.collection_name)
        self.collection = self.client.create_collection(
            name=self.collection_name,
            metadata={"description": "YouTube transcript embeddings"}
        )
