# 🎥 YouTube Transcript RAG System

A powerful **Retrieval-Augmented Generation (RAG)** system that allows you to ask questions about YouTube videos using their transcripts.

## ✨ Features

- 📹 Automatic Transcript Extraction
- ✂️ Smart Text Chunking
- 🧮 Embeddings with Google Gemini
- 💾 Vector Database (ChromaDB)
- 🔍 Semantic Search
- 🤖 AI-Powered Answers
- 🌐 REST API (FastAPI)
- 💻 CLI Interface

## 🚀 Quick Start

1. Install dependencies:

```bash
pip install -r requirements.txt
```

2. Set up your API key:

```bash
copy .env.example .env
# Edit .env and add your GOOGLE_API_KEY
```

3. Run the CLI:

```bash
python main.py
```

Or start the API server:

```bash
python -m uvicorn api.main:app --reload
```

Visit `http://localhost:8000/docs` for API documentation.

## 📖 Usage

### CLI Example

```bash
python main.py
# Choose option 1 to process a video
# Choose option 2 to ask questions
```

### Python Example

```python
from rag.pipeline import YouTubeRAGPipeline

pipeline = YouTubeRAGPipeline()
pipeline.process_video("https://www.youtube.com/watch?v=VIDEO_ID")
answer = pipeline.ask_question("What is the main idea?")
print(answer['answer'])
```

### API Example

```bash
# Process video
curl -X POST "http://localhost:8000/process" \
  -H "Content-Type: application/json" \
  -d '{"video_url": "https://www.youtube.com/watch?v=VIDEO_ID"}'

# Ask question
curl -X POST "http://localhost:8000/ask" \
  -H "Content-Type: application/json" \
  -d '{"question": "What is the main idea?", "video_url": "..."}'
```

## 📁 Project Structure

```
youtube_reseracher/
├── api/              # FastAPI application
├── rag/              # RAG components
├── utils/            # Utilities
├── config.py         # Configuration
├── main.py          # CLI interface
└── requirements.txt
```

## ⚙️ Configuration

Edit `config.py` to customize chunking, embeddings, and retrieval settings.

## 🔧 Get Google API Key

1. Visit [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Create a new API key
3. Add it to your `.env` file

## 📝 License

MIT License - Open Source

---

Built with ❤️ using Python, Google Gemini AI, and ChromaDB
