"""
Utilities for extracting YouTube video transcripts
"""
from youtube_transcript_api import YouTubeTranscriptApi
from urllib.parse import urlparse, parse_qs
from typing import Optional, List, Dict
import re


def extract_video_id(url: str) -> Optional[str]:
    """
    Extract video ID from various YouTube URL formats
    
    Args:
        url: YouTube URL (supports youtube.com, youtu.be, etc.)
        
    Returns:
        Video ID or None if invalid
    """
    # Pattern for youtu.be short links
    if 'youtu.be' in url:
        return url.split('/')[-1].split('?')[0]
    
    # Pattern for youtube.com links
    parsed_url = urlparse(url)
    if parsed_url.hostname in ['www.youtube.com', 'youtube.com', 'm.youtube.com']:
        if parsed_url.path == '/watch':
            query_params = parse_qs(parsed_url.query)
            return query_params.get('v', [None])[0]
        elif parsed_url.path.startswith('/embed/'):
            return parsed_url.path.split('/')[2]
        elif parsed_url.path.startswith('/v/'):
            return parsed_url.path.split('/')[2]
    
    # Try to extract 11-character video ID pattern
    match = re.search(r'([a-zA-Z0-9_-]{11})', url)
    if match:
        return match.group(1)
    
    return None


def get_transcript(video_url: str, languages: List[str] = ['en']) -> Dict:
    """
    Fetch transcript for a YouTube video
    
    Args:
        video_url: YouTube video URL
        languages: List of preferred languages (default: English)
        
    Returns:
        Dictionary with video_id, transcript text, and metadata
        
    Raises:
        ValueError: If video ID cannot be extracted
        Exception: If transcript cannot be fetched
    """
    video_id = extract_video_id(video_url)
    
    if not video_id:
        raise ValueError(f"Could not extract video ID from URL: {video_url}")
    
    try:
        # Fetch transcript using the new API
        api = YouTubeTranscriptApi()
        transcript_data = api.fetch(
            video_id, 
            languages=languages
        )
        
        # Extract the transcript list from the FetchedTranscript object
        # snippets is a list of FetchedTranscriptSnippet objects (with text, start, duration attributes)
        transcript_list = [
            {
                'text': s.text,
                'start': s.start,
                'duration': s.duration
            }
            for s in transcript_data.snippets
        ]
        
        # Combine all transcript segments
        full_transcript = " ".join([entry['text'] for entry in transcript_list])
        
        # Get metadata
        metadata = {
            'video_id': video_id,
            'video_url': f"https://www.youtube.com/watch?v={video_id}",
            'language': transcript_data.language_code if hasattr(transcript_data, 'language_code') else 'en',
            'duration': transcript_list[-1]['start'] + transcript_list[-1]['duration'] if transcript_list else 0
        }
        
        return {
            'video_id': video_id,
            'transcript': full_transcript,
            'metadata': metadata,
            'segments': transcript_list
        }
        
    except Exception as e:
        raise Exception(f"Failed to fetch transcript for video {video_id}: {str(e)}")


def format_transcript_with_timestamps(segments: List[Dict]) -> str:
    """
    Format transcript with timestamps for better context
    
    Args:
        segments: List of transcript segments with timestamps
        
    Returns:
        Formatted transcript string
    """
    formatted_lines = []
    for segment in segments:
        timestamp = format_timestamp(segment['start'])
        text = segment['text']
        formatted_lines.append(f"[{timestamp}] {text}")
    
    return "\n".join(formatted_lines)


def format_timestamp(seconds: float) -> str:
    """
    Convert seconds to MM:SS or HH:MM:SS format
    
    Args:
        seconds: Time in seconds
        
    Returns:
        Formatted timestamp string
    """
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    
    if hours > 0:
        return f"{hours:02d}:{minutes:02d}:{secs:02d}"
    else:
        return f"{minutes:02d}:{secs:02d}"
