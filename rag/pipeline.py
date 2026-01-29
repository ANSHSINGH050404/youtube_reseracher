"""
Complete RAG pipeline for YouTube transcript Q&A
"""
from typing import Dict, List, Optional
from utils.youtube_utils import get_transcript
from utils.text_processing import chunk_text
from rag.embeddings import EmbeddingGenerator
from rag.vector_store import VectorStore
from rag.llm import GeminiLLM
import config


class YouTubeRAGPipeline:
    """End-to-end RAG pipeline for YouTube video Q&A"""
    
    def __init__(self, api_key: str = None):
        """
        Initialize the RAG pipeline
        
        Args:
            api_key: Google API key (uses config if not provided)
        """
        self.embedding_generator = EmbeddingGenerator(api_key)
        self.vector_store = VectorStore()
        self.llm = GeminiLLM(api_key)
    
    def process_video(self, video_url: str, chunk_size: int = None, overlap: int = None) -> Dict:
        """
        Process a YouTube video: extract transcript, chunk, embed, and store
        
        Args:
            video_url: YouTube video URL
            chunk_size: Optional custom chunk size
            overlap: Optional custom overlap size
            
        Returns:
            Processing results with metadata
        """
        try:
            # Step 1: Extract transcript
            print(f"📹 Extracting transcript from {video_url}...")
            transcript_data = get_transcript(video_url)
            
            # Step 2: Chunk the transcript
            print("✂️  Chunking transcript...")
            chunk_size = chunk_size or config.CHUNK_SIZE
            overlap = overlap or config.CHUNK_OVERLAP
            
            chunks = chunk_text(
                transcript_data['transcript'],
                chunk_size=chunk_size,
                overlap=overlap
            )
            
            print(f"   Created {len(chunks)} chunks")
            
            # Step 3: Generate embeddings
            print("🧮 Generating embeddings...")
            chunks_with_embeddings = self.embedding_generator.embed_chunks(chunks)
            
            # Step 4: Store in vector database
            print("💾 Storing in vector database...")
            self.vector_store.add_chunks(
                chunks_with_embeddings,
                transcript_data['metadata']
            )
            
            print("✅ Video processed successfully!")
            
            return {
                'success': True,
                'video_id': transcript_data['video_id'],
                'video_url': transcript_data['metadata']['video_url'],
                'chunks_created': len(chunks),
                'transcript_length': len(transcript_data['transcript']),
                'metadata': transcript_data['metadata']
            }
            
        except Exception as e:
            print(f"❌ Error processing video: {str(e)}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def ask_question(
        self, 
        question: str, 
        video_url: Optional[str] = None,
        video_id: Optional[str] = None,
        n_results: int = None
    ) -> Dict:
        """
        Ask a question about a video or all videos
        
        Args:
            question: User's question
            video_url: Optional specific video URL to search
            video_id: Optional specific video ID to search
            n_results: Number of context chunks to retrieve
            
        Returns:
            Answer with metadata
        """
        try:
            # Extract video_id from URL if provided
            if video_url and not video_id:
                from utils.youtube_utils import extract_video_id
                video_id = extract_video_id(video_url)
            
            # Step 1: Generate query embedding
            print(f"🔍 Searching for relevant context...")
            query_embedding = self.embedding_generator.generate_query_embedding(question)
            
            # Step 2: Retrieve relevant chunks
            if video_id:
                results = self.vector_store.search_by_video(
                    query_embedding=query_embedding,
                    video_id=video_id,
                    n_results=n_results
                )
            else:
                results = self.vector_store.search(
                    query_embedding=query_embedding,
                    n_results=n_results
                )
            
            if not results['documents']:
                return {
                    'success': False,
                    'answer': "No relevant context found. Please make sure the video has been processed first.",
                    'question': question
                }
            
            print(f"   Found {len(results['documents'])} relevant chunks")
            
            # Step 3: Generate answer using LLM
            print("🤖 Generating answer...")
            video_metadata = results['metadatas'][0] if results['metadatas'] else None
            
            answer_data = self.llm.generate_answer(
                question=question,
                context_chunks=results['documents'],
                video_metadata=video_metadata
            )
            
            # Add retrieval metadata
            answer_data['retrieval'] = {
                'chunks_retrieved': len(results['documents']),
                'relevance_scores': results['distances'],
                'sources': results['metadatas']
            }
            
            print("✅ Answer generated!")
            return answer_data
            
        except Exception as e:
            print(f"❌ Error answering question: {str(e)}")
            return {
                'success': False,
                'answer': f"Error: {str(e)}",
                'question': question,
                'error': str(e)
            }
    
    def summarize_video(self, video_url: str) -> Dict:
        """
        Generate a summary of a video
        
        Args:
            video_url: YouTube video URL
            
        Returns:
            Summary with metadata
        """
        try:
            # Get transcript
            transcript_data = get_transcript(video_url)
            
            # Generate summary
            summary = self.llm.summarize_transcript(transcript_data['transcript'])
            
            return {
                'success': True,
                'summary': summary,
                'video_id': transcript_data['video_id'],
                'video_url': transcript_data['metadata']['video_url'],
                'metadata': transcript_data['metadata']
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def get_stats(self) -> Dict:
        """
        Get statistics about the vector store
        
        Returns:
            Statistics dictionary
        """
        return self.vector_store.get_collection_stats()
    
    def delete_video(self, video_url: str = None, video_id: str = None) -> Dict:
        """
        Delete a video from the vector store
        
        Args:
            video_url: YouTube video URL
            video_id: YouTube video ID
            
        Returns:
            Deletion result
        """
        try:
            if video_url and not video_id:
                from utils.youtube_utils import extract_video_id
                video_id = extract_video_id(video_url)
            
            if not video_id:
                return {
                    'success': False,
                    'error': 'Video ID or URL required'
                }
            
            self.vector_store.delete_video(video_id)
            
            return {
                'success': True,
                'video_id': video_id,
                'message': 'Video deleted successfully'
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
