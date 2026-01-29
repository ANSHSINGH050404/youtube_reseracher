"""
LLM operations using Google Gemini
"""
from google import genai
from google.genai import types
from typing import List, Dict, Optional
import config


class GeminiLLM:
    """Interface for Google Gemini LLM"""
    
    def __init__(self, api_key: str = None):
        """
        Initialize Gemini LLM
        
        Args:
            api_key: Google API key (uses config if not provided)
        """
        self.api_key = api_key or config.GOOGLE_API_KEY
        if not self.api_key:
            raise ValueError("Google API key is required. Set GOOGLE_API_KEY in .env file")
        
        self.client = genai.Client(api_key=self.api_key)
        self.model = "gemini-2.5-flash"
        
        # Generation config
        self.generation_config = types.GenerateContentConfig(
            temperature=config.TEMPERATURE,
            max_output_tokens=config.MAX_OUTPUT_TOKENS,
        )
    
    def generate_answer(
        self, 
        question: str, 
        context_chunks: List[str],
        video_metadata: Optional[Dict] = None
    ) -> Dict:
        """
        Generate an answer based on retrieved context
        
        Args:
            question: User's question
            context_chunks: Retrieved relevant text chunks
            video_metadata: Optional video metadata
            
        Returns:
            Dictionary with answer and metadata
        """
        # Build context from chunks
        context = "\n\n".join([
            f"[Context {i+1}]\n{chunk}" 
            for i, chunk in enumerate(context_chunks)
        ])
        
        # Build prompt
        prompt = self._build_rag_prompt(question, context, video_metadata)
        
        try:
            # Generate response
            response = self.client.models.generate_content(
                model=self.model,
                contents=prompt,
                config=self.generation_config
            )
            
            return {
                'answer': response.text,
                'question': question,
                'context_used': len(context_chunks),
                'success': True
            }
        except Exception as e:
            return {
                'answer': f"Error generating answer: {str(e)}",
                'question': question,
                'context_used': 0,
                'success': False,
                'error': str(e)
            }
    
    def _build_rag_prompt(
        self, 
        question: str, 
        context: str,
        video_metadata: Optional[Dict] = None
    ) -> str:
        """
        Build RAG prompt for the LLM
        
        Args:
            question: User's question
            context: Retrieved context
            video_metadata: Optional video metadata
            
        Returns:
            Formatted prompt
        """
        video_info = ""
        if video_metadata:
            video_info = f"\nVideo URL: {video_metadata.get('video_url', 'N/A')}\n"
        
        prompt = f"""You are a helpful AI assistant that answers questions about YouTube videos based on their transcripts.

{video_info}
Context from the video transcript:
{context}

User Question: {question}

Instructions:
1. Answer the question using ONLY the information provided in the context above
2. If the context doesn't contain enough information to answer the question, say so clearly
3. Be specific and cite relevant parts of the transcript when possible
4. Keep your answer concise but complete
5. If you mention specific points, you can reference them as they appear in the context sections

Answer:"""
        
        return prompt
    
    def summarize_transcript(self, transcript: str, max_length: int = 500) -> str:
        """
        Generate a summary of the transcript
        
        Args:
            transcript: Full transcript text
            max_length: Maximum length of summary in words
            
        Returns:
            Summary text
        """
        prompt = f"""Summarize the following YouTube video transcript in about {max_length} words or less.
Focus on the main ideas, key points, and important takeaways.

Transcript:
{transcript[:10000]}  # Limit to avoid token limits

Summary:"""
        
        try:
            response = self.client.models.generate_content(
                model=self.model,
                contents=prompt,
                config=self.generation_config
            )
            return response.text
        except Exception as e:
            return f"Error generating summary: {str(e)}"
    
    def extract_key_points(self, transcript: str, num_points: int = 5) -> List[str]:
        """
        Extract key points from the transcript
        
        Args:
            transcript: Full transcript text
            num_points: Number of key points to extract
            
        Returns:
            List of key points
        """
        prompt = f"""Extract the {num_points} most important key points from this YouTube video transcript.
Return them as a numbered list.

Transcript:
{transcript[:10000]}

Key Points:"""
        
        try:
            response = self.client.models.generate_content(
                model=self.model,
                contents=prompt,
                config=self.generation_config
            )
            # Parse the response into a list
            points = response.text.strip().split('\n')
            return [p.strip() for p in points if p.strip()]
        except Exception as e:
            return [f"Error extracting key points: {str(e)}"]
