"""
Text processing utilities for chunking and cleaning
"""
from typing import List, Dict
import re


def clean_text(text: str) -> str:
    """
    Clean and normalize transcript text
    
    Args:
        text: Raw transcript text
        
    Returns:
        Cleaned text
    """
    # Remove extra whitespace
    text = re.sub(r'\s+', ' ', text)
    
    # Remove special characters but keep punctuation
    text = re.sub(r'[^\w\s.,!?;:\-\']', '', text)
    
    # Strip leading/trailing whitespace
    text = text.strip()
    
    return text


def chunk_text(text: str, chunk_size: int = 1000, overlap: int = 200) -> List[Dict[str, any]]:
    """
    Split text into overlapping chunks for better context preservation
    
    Args:
        text: Text to chunk
        chunk_size: Maximum characters per chunk
        overlap: Number of overlapping characters between chunks
        
    Returns:
        List of chunk dictionaries with text and metadata
    """
    # Clean the text first
    text = clean_text(text)
    
    chunks = []
    start = 0
    chunk_id = 0
    
    while start < len(text):
        # Calculate end position
        end = start + chunk_size
        
        # If this isn't the last chunk, try to break at sentence boundary
        if end < len(text):
            # Look for sentence endings near the chunk boundary
            sentence_end = max(
                text.rfind('. ', start, end),
                text.rfind('! ', start, end),
                text.rfind('? ', start, end)
            )
            
            # If we found a sentence boundary, use it
            if sentence_end > start + chunk_size // 2:
                end = sentence_end + 1
        
        # Extract chunk
        chunk_text = text[start:end].strip()
        
        if chunk_text:
            chunks.append({
                'chunk_id': chunk_id,
                'text': chunk_text,
                'start_char': start,
                'end_char': end,
                'length': len(chunk_text)
            })
            chunk_id += 1
        
        # Move start position (with overlap)
        start = end - overlap if end < len(text) else len(text)
    
    return chunks


def chunk_text_by_sentences(text: str, max_sentences: int = 10, overlap_sentences: int = 2) -> List[Dict[str, any]]:
    """
    Split text into chunks by sentence count
    
    Args:
        text: Text to chunk
        max_sentences: Maximum sentences per chunk
        overlap_sentences: Number of overlapping sentences
        
    Returns:
        List of chunk dictionaries
    """
    # Clean text
    text = clean_text(text)
    
    # Split into sentences
    sentences = re.split(r'(?<=[.!?])\s+', text)
    
    chunks = []
    chunk_id = 0
    i = 0
    
    while i < len(sentences):
        # Get chunk sentences
        chunk_sentences = sentences[i:i + max_sentences]
        chunk_text = ' '.join(chunk_sentences)
        
        if chunk_text.strip():
            chunks.append({
                'chunk_id': chunk_id,
                'text': chunk_text,
                'sentence_start': i,
                'sentence_end': i + len(chunk_sentences),
                'sentence_count': len(chunk_sentences)
            })
            chunk_id += 1
        
        # Move to next chunk with overlap
        i += max_sentences - overlap_sentences
    
    return chunks


def extract_keywords(text: str, top_n: int = 10) -> List[str]:
    """
    Extract potential keywords from text (simple frequency-based)
    
    Args:
        text: Input text
        top_n: Number of top keywords to return
        
    Returns:
        List of keywords
    """
    # Convert to lowercase and split
    words = re.findall(r'\b[a-z]{4,}\b', text.lower())
    
    # Common stop words to filter out
    stop_words = {
        'that', 'this', 'with', 'from', 'have', 'been', 'were', 'will',
        'would', 'could', 'should', 'about', 'which', 'their', 'there',
        'these', 'those', 'when', 'where', 'what', 'how', 'why', 'who'
    }
    
    # Filter stop words
    words = [w for w in words if w not in stop_words]
    
    # Count frequency
    word_freq = {}
    for word in words:
        word_freq[word] = word_freq.get(word, 0) + 1
    
    # Sort by frequency
    sorted_words = sorted(word_freq.items(), key=lambda x: x[1], reverse=True)
    
    return [word for word, _ in sorted_words[:top_n]]
