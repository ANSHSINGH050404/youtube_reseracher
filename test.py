"""
Quick test script to verify the system works
"""
from rag.pipeline import YouTubeRAGPipeline
import sys


def test_system():
    """Test the YouTube RAG system"""
    print("=" * 60)
    print("🧪 Testing YouTube RAG System")
    print("=" * 60)
    
    try:
        # Initialize pipeline
        print("\n1. Initializing pipeline...")
        pipeline = YouTubeRAGPipeline()
        print("   ✅ Pipeline initialized")
        
        # Get test video URL
        print("\n2. Enter a YouTube URL to test:")
        print("   (Example: https://www.youtube.com/watch?v=dQw4w9WgXcQ)")
        video_url = input("   URL: ").strip()
        
        if not video_url:
            print("   ❌ No URL provided. Exiting.")
            return
        
        # Process video
        print(f"\n3. Processing video: {video_url}")
        result = pipeline.process_video(video_url)
        
        if not result['success']:
            print(f"   ❌ Error: {result['error']}")
            return
        
        print(f"   ✅ Video processed successfully!")
        print(f"      - Video ID: {result['video_id']}")
        print(f"      - Chunks created: {result['chunks_created']}")
        print(f"      - Transcript length: {result['transcript_length']} chars")
        
        # Ask a test question
        print("\n4. Testing question answering...")
        test_question = "What is this video about?"
        print(f"   Question: {test_question}")
        
        answer = pipeline.ask_question(test_question, video_url=video_url)
        
        if answer['success']:
            print(f"\n   ✅ Answer generated!")
            print("\n" + "=" * 60)
            print("📝 ANSWER:")
            print("=" * 60)
            print(answer['answer'])
            print("=" * 60)
            print(f"\n   Context chunks used: {answer.get('context_used', 0)}")
        else:
            print(f"   ❌ Error: {answer.get('error', 'Unknown error')}")
        
        # Get stats
        print("\n5. System statistics:")
        stats = pipeline.get_stats()
        print(f"   - Total documents: {stats['total_documents']}")
        print(f"   - Collection: {stats['collection_name']}")
        
        print("\n" + "=" * 60)
        print("✅ All tests completed successfully!")
        print("=" * 60)
        
    except Exception as e:
        print(f"\n❌ Test failed: {str(e)}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    test_system()
