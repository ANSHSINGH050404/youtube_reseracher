"""
CLI interface for YouTube RAG system
"""
from rag.pipeline import YouTubeRAGPipeline
import sys


def main():
    """Main CLI interface"""
    print("=" * 60)
    print("🎥 YouTube Transcript RAG System")
    print("=" * 60)
    print()
    
    # Initialize pipeline
    try:
        pipeline = YouTubeRAGPipeline()
    except ValueError as e:
        print(f"❌ Configuration Error: {e}")
        print("\nPlease set GOOGLE_API_KEY in your .env file")
        sys.exit(1)
    
    while True:
        print("\nOptions:")
        print("1. Process a new video")
        print("2. Ask a question")
        print("3. Summarize a video")
        print("4. View statistics")
        print("5. Delete a video")
        print("6. Exit")
        print()
        
        choice = input("Enter your choice (1-6): ").strip()
        
        if choice == "1":
            # Process video
            video_url = input("\nEnter YouTube URL: ").strip()
            if video_url:
                result = pipeline.process_video(video_url)
                if result['success']:
                    print(f"\n✅ Video processed successfully!")
                    print(f"   Video ID: {result['video_id']}")
                    print(f"   Chunks created: {result['chunks_created']}")
                    print(f"   Transcript length: {result['transcript_length']} characters")
                else:
                    print(f"\n❌ Error: {result['error']}")
        
        elif choice == "2":
            # Ask question
            question = input("\nEnter your question: ").strip()
            if question:
                video_url = input("Enter video URL (or press Enter to search all videos): ").strip()
                video_url = video_url if video_url else None
                
                result = pipeline.ask_question(question, video_url=video_url)
                if result['success']:
                    print("\n" + "=" * 60)
                    print("📝 Answer:")
                    print("=" * 60)
                    print(result['answer'])
                    print("\n" + "=" * 60)
                    print(f"Context chunks used: {result.get('context_used', 0)}")
                    if result.get('retrieval'):
                        print(f"Chunks retrieved: {result['retrieval']['chunks_retrieved']}")
                else:
                    print(f"\n❌ Error: {result.get('error', 'Unknown error')}")
        
        elif choice == "3":
            # Summarize video
            video_url = input("\nEnter YouTube URL: ").strip()
            if video_url:
                result = pipeline.summarize_video(video_url)
                if result['success']:
                    print("\n" + "=" * 60)
                    print("📋 Summary:")
                    print("=" * 60)
                    print(result['summary'])
                    print("\n" + "=" * 60)
                else:
                    print(f"\n❌ Error: {result['error']}")
        
        elif choice == "4":
            # View statistics
            stats = pipeline.get_stats()
            print("\n" + "=" * 60)
            print("📊 Statistics:")
            print("=" * 60)
            print(f"Collection: {stats['collection_name']}")
            print(f"Total documents: {stats['total_documents']}")
            print(f"Storage location: {stats['persist_directory']}")
            print("=" * 60)
        
        elif choice == "5":
            # Delete video
            video_url = input("\nEnter YouTube URL to delete: ").strip()
            if video_url:
                confirm = input("Are you sure? (yes/no): ").strip().lower()
                if confirm == "yes":
                    result = pipeline.delete_video(video_url=video_url)
                    if result['success']:
                        print(f"\n✅ {result['message']}")
                    else:
                        print(f"\n❌ Error: {result['error']}")
        
        elif choice == "6":
            print("\n👋 Goodbye!")
            break
        
        else:
            print("\n❌ Invalid choice. Please enter 1-6.")


if __name__ == "__main__":
    main()
