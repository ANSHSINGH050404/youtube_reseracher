"""
Example usage of the YouTube RAG system
Demonstrates various features and use cases
"""
from rag.pipeline import YouTubeRAGPipeline


def example_basic_usage():
    """Basic usage example"""
    print("\n" + "=" * 60)
    print("Example 1: Basic Usage")
    print("=" * 60)
    
    # Initialize pipeline
    pipeline = YouTubeRAGPipeline()
    
    # Process a video
    video_url = "https://www.youtube.com/watch?v=dQw4w9WgXcQ"
    print(f"\nProcessing: {video_url}")
    
    result = pipeline.process_video(video_url)
    if result['success']:
        print(f"✅ Processed {result['chunks_created']} chunks")
    
    # Ask a question
    question = "What is this video about?"
    print(f"\nQuestion: {question}")
    
    answer = pipeline.ask_question(question, video_url=video_url)
    if answer['success']:
        print(f"\nAnswer: {answer['answer']}")


def example_multiple_questions():
    """Ask multiple questions about the same video"""
    print("\n" + "=" * 60)
    print("Example 2: Multiple Questions")
    print("=" * 60)
    
    pipeline = YouTubeRAGPipeline()
    video_url = "https://www.youtube.com/watch?v=dQw4w9WgXcQ"
    
    # Process once
    pipeline.process_video(video_url)
    
    # Ask multiple questions
    questions = [
        "What is the main topic?",
        "Who is the speaker?",
        "What are the key takeaways?",
        "Are there any examples mentioned?"
    ]
    
    for q in questions:
        print(f"\nQ: {q}")
        answer = pipeline.ask_question(q, video_url=video_url)
        if answer['success']:
            print(f"A: {answer['answer'][:200]}...")  # First 200 chars


def example_summarization():
    """Summarize a video"""
    print("\n" + "=" * 60)
    print("Example 3: Video Summarization")
    print("=" * 60)
    
    pipeline = YouTubeRAGPipeline()
    video_url = "https://www.youtube.com/watch?v=dQw4w9WgXcQ"
    
    print(f"\nSummarizing: {video_url}")
    result = pipeline.summarize_video(video_url)
    
    if result['success']:
        print(f"\nSummary:\n{result['summary']}")


def example_batch_processing():
    """Process multiple videos"""
    print("\n" + "=" * 60)
    print("Example 4: Batch Processing")
    print("=" * 60)
    
    pipeline = YouTubeRAGPipeline()
    
    videos = [
        "https://www.youtube.com/watch?v=VIDEO1",
        "https://www.youtube.com/watch?v=VIDEO2",
        "https://www.youtube.com/watch?v=VIDEO3"
    ]
    
    for video in videos:
        print(f"\nProcessing: {video}")
        result = pipeline.process_video(video)
        if result['success']:
            print(f"  ✅ {result['chunks_created']} chunks created")
        else:
            print(f"  ❌ Error: {result['error']}")


def example_search_all_videos():
    """Search across all processed videos"""
    print("\n" + "=" * 60)
    print("Example 5: Search All Videos")
    print("=" * 60)
    
    pipeline = YouTubeRAGPipeline()
    
    # Don't specify a video_url to search all videos
    question = "What are best practices for Python development?"
    print(f"\nSearching all videos for: {question}")
    
    answer = pipeline.ask_question(question)
    if answer['success']:
        print(f"\nAnswer: {answer['answer']}")
        print(f"\nSources used: {len(answer['retrieval']['sources'])} chunks")


def example_custom_chunking():
    """Use custom chunking parameters"""
    print("\n" + "=" * 60)
    print("Example 6: Custom Chunking")
    print("=" * 60)
    
    pipeline = YouTubeRAGPipeline()
    video_url = "https://www.youtube.com/watch?v=dQw4w9WgXcQ"
    
    # Use smaller chunks for more precise retrieval
    result = pipeline.process_video(
        video_url,
        chunk_size=500,  # Smaller chunks
        overlap=100      # Less overlap
    )
    
    if result['success']:
        print(f"✅ Created {result['chunks_created']} smaller chunks")


def example_statistics():
    """View system statistics"""
    print("\n" + "=" * 60)
    print("Example 7: Statistics")
    print("=" * 60)
    
    pipeline = YouTubeRAGPipeline()
    
    stats = pipeline.get_stats()
    print(f"\nCollection: {stats['collection_name']}")
    print(f"Total documents: {stats['total_documents']}")
    print(f"Storage: {stats['persist_directory']}")


def example_delete_video():
    """Delete a video from the database"""
    print("\n" + "=" * 60)
    print("Example 8: Delete Video")
    print("=" * 60)
    
    pipeline = YouTubeRAGPipeline()
    video_url = "https://www.youtube.com/watch?v=dQw4w9WgXcQ"
    
    result = pipeline.delete_video(video_url=video_url)
    if result['success']:
        print(f"✅ {result['message']}")


if __name__ == "__main__":
    print("=" * 60)
    print("🎥 YouTube RAG System - Usage Examples")
    print("=" * 60)
    
    print("\nAvailable examples:")
    print("1. Basic Usage")
    print("2. Multiple Questions")
    print("3. Video Summarization")
    print("4. Batch Processing")
    print("5. Search All Videos")
    print("6. Custom Chunking")
    print("7. Statistics")
    print("8. Delete Video")
    
    choice = input("\nSelect example (1-8) or 'all' to run all: ").strip()
    
    examples = {
        '1': example_basic_usage,
        '2': example_multiple_questions,
        '3': example_summarization,
        '4': example_batch_processing,
        '5': example_search_all_videos,
        '6': example_custom_chunking,
        '7': example_statistics,
        '8': example_delete_video
    }
    
    if choice == 'all':
        for func in examples.values():
            try:
                func()
            except Exception as e:
                print(f"❌ Error: {e}")
    elif choice in examples:
        try:
            examples[choice]()
        except Exception as e:
            print(f"❌ Error: {e}")
    else:
        print("Invalid choice")
