"""
Setup verification script
Checks if all dependencies and configurations are correct
"""
import sys
import os


def check_python_version():
    """Check Python version"""
    print("Checking Python version...")
    version = sys.version_info
    if version.major >= 3 and version.minor >= 8:
        print(f"  ✅ Python {version.major}.{version.minor}.{version.micro}")
        return True
    else:
        print(f"  ❌ Python {version.major}.{version.minor}.{version.micro} (need 3.8+)")
        return False


def check_dependencies():
    """Check if required packages are installed"""
    print("\nChecking dependencies...")
    required = [
        'fastapi',
        'uvicorn',
        'youtube_transcript_api',
        'google.generativeai',
        'chromadb',
        'pydantic',
        'dotenv'
    ]
    
    all_installed = True
    for package in required:
        try:
            if package == 'dotenv':
                __import__('dotenv')
            elif package == 'google.generativeai':
                __import__('google.generativeai')
            else:
                __import__(package)
            print(f"  ✅ {package}")
        except ImportError:
            print(f"  ❌ {package} (not installed)")
            all_installed = False
    
    return all_installed


def check_env_file():
    """Check if .env file exists and has API key"""
    print("\nChecking environment configuration...")
    
    if not os.path.exists('.env'):
        print("  ❌ .env file not found")
        print("     Run: copy .env.example .env")
        return False
    
    print("  ✅ .env file exists")
    
    # Check if API key is set
    from dotenv import load_dotenv
    load_dotenv()
    
    api_key = os.getenv('GOOGLE_API_KEY')
    if not api_key or api_key == 'your_gemini_api_key_here':
        print("  ❌ GOOGLE_API_KEY not configured")
        print("     Edit .env and add your API key")
        return False
    
    print("  ✅ GOOGLE_API_KEY is set")
    return True


def check_project_structure():
    """Check if all required files exist"""
    print("\nChecking project structure...")
    
    required_files = [
        'config.py',
        'main.py',
        'requirements.txt',
        'api/main.py',
        'api/models.py',
        'rag/pipeline.py',
        'rag/embeddings.py',
        'rag/vector_store.py',
        'rag/llm.py',
        'utils/youtube_utils.py',
        'utils/text_processing.py'
    ]
    
    all_exist = True
    for file in required_files:
        if os.path.exists(file):
            print(f"  ✅ {file}")
        else:
            print(f"  ❌ {file} (missing)")
            all_exist = False
    
    return all_exist


def test_imports():
    """Test if core modules can be imported"""
    print("\nTesting imports...")
    
    try:
        import config
        print("  ✅ config")
    except Exception as e:
        print(f"  ❌ config: {e}")
        return False
    
    try:
        from utils.youtube_utils import extract_video_id
        print("  ✅ utils.youtube_utils")
    except Exception as e:
        print(f"  ❌ utils.youtube_utils: {e}")
        return False
    
    try:
        from rag.pipeline import YouTubeRAGPipeline
        print("  ✅ rag.pipeline")
    except Exception as e:
        print(f"  ❌ rag.pipeline: {e}")
        return False
    
    return True


def test_api_connection():
    """Test if Google API is accessible"""
    print("\nTesting Google API connection...")
    
    try:
        import google.generativeai as genai
        from dotenv import load_dotenv
        load_dotenv()
        
        api_key = os.getenv('GOOGLE_API_KEY')
        if not api_key or api_key == 'your_gemini_api_key_here':
            print("  ⚠️  Skipped (API key not configured)")
            return True
        
        genai.configure(api_key=api_key)
        
        # Try a simple embedding
        result = genai.embed_content(
            model="models/embedding-001",
            content="test",
            task_type="retrieval_document"
        )
        
        if result and 'embedding' in result:
            print("  ✅ Google API connection successful")
            return True
        else:
            print("  ❌ Unexpected API response")
            return False
            
    except Exception as e:
        print(f"  ❌ API connection failed: {e}")
        return False


def main():
    """Run all checks"""
    print("=" * 60)
    print("🔍 YouTube RAG System - Setup Verification")
    print("=" * 60)
    
    checks = [
        ("Python Version", check_python_version),
        ("Dependencies", check_dependencies),
        ("Environment File", check_env_file),
        ("Project Structure", check_project_structure),
        ("Module Imports", test_imports),
        ("API Connection", test_api_connection)
    ]
    
    results = []
    for name, check_func in checks:
        try:
            result = check_func()
            results.append((name, result))
        except Exception as e:
            print(f"\n❌ Error during {name}: {e}")
            results.append((name, False))
    
    # Summary
    print("\n" + "=" * 60)
    print("📊 Summary")
    print("=" * 60)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status} - {name}")
    
    print("\n" + "=" * 60)
    if passed == total:
        print("✅ All checks passed! System is ready to use.")
        print("\nNext steps:")
        print("  1. Run: python test.py")
        print("  2. Or: python main.py")
        print("  3. Or: python -m uvicorn api.main:app --reload")
    else:
        print(f"⚠️  {total - passed} check(s) failed. Please fix the issues above.")
        print("\nCommon fixes:")
        print("  - Install dependencies: pip install -r requirements.txt")
        print("  - Create .env file: copy .env.example .env")
        print("  - Add API key to .env file")
    print("=" * 60)


if __name__ == "__main__":
    main()
