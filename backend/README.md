# AI Document Intelligence Platform - Backend

Enterprise-grade AI-powered document intelligence platform with email processing, OCR, RAG, LLM classification, and multi-agent workflows.

## Features

- **Email Integration**: Gmail IMAP integration for automatic email fetching
- **Document Processing**: PDF extraction, OCR for scanned documents, text extraction
- **AI Classification**: LLM-powered document classification and entity extraction
- **RAG System**: Semantic search and question answering using ChromaDB vector store
- **Multi-Agent Workflows**: LangGraph-based processing pipelines
- **RESTful API**: FastAPI with async/await, automatic documentation
- **Background Processing**: Celery workers for async tasks
- **Authentication**: JWT-based authentication with role-based access control
- **Observability**: Structured logging, LangSmith integration

## Tech Stack

- **Framework**: FastAPI + Uvicorn
- **Database**: PostgreSQL with SQLAlchemy async
- **Vector Store**: ChromaDB
- **AI/ML**: OpenAI GPT-4, LangChain, LangGraph
- **Task Queue**: Celery + Redis
- **OCR**: Tesseract + OpenCV
- **PDF**: PyMuPDF

## Project Structure

```
backend/
├── app/
│   ├── agents/          # LangGraph multi-agent workflows
│   ├── api/             # FastAPI routes (auth, documents, chat)
│   ├── core/            # Configuration, security, logging
│   ├── db/              # Database models and session management
│   ├── ml/              # Machine learning utilities
│   ├── rag/             # RAG pipeline (vectorstore, retriever, pipeline)
│   ├── schemas/         # Pydantic models for validation
│   ├── services/        # Business logic (document, email, LLM, embedding)
│   ├── tasks/           # Celery workers
│   └── utils/           # Utilities (email client, PDF, OCR)
└── tests/               # Test suite
```

## Setup

### Prerequisites

- Python 3.11+
- PostgreSQL 14+
- Redis 7+
- Tesseract OCR

### Installation

1. **Clone the repository**
```bash
cd backend
```

2. **Create virtual environment**
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Install Tesseract OCR**
```bash
# macOS
brew install tesseract

# Ubuntu/Debian
sudo apt-get install tesseract-ocr

# Windows
# Download from: https://github.com/UB-Mannheim/tesseract/wiki
```

5. **Configure environment variables**
```bash
cp .env.example .env
# Edit .env with your configuration
```

6. **Initialize database**
```bash
# The application will create tables automatically on startup
# Or use Alembic for migrations:
alembic upgrade head
```

### Running the Application

1. **Start Redis** (for Celery)
```bash
redis-server
```

2. **Start Celery worker** (in separate terminal)
```bash
celery -A app.tasks.celery_app worker --loglevel=info
```

3. **Start Celery beat** (for periodic tasks, optional)
```bash
celery -A app.tasks.celery_app beat --loglevel=info
```

4. **Start FastAPI server**
```bash
# Development
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Production
gunicorn app.main:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
```

The API will be available at:
- API: http://localhost:8000
- Docs: http://localhost:8000/api/docs
- ReDoc: http://localhost:8000/api/redoc

## API Endpoints

### Authentication
- `POST /api/v1/auth/register` - Register new user
- `POST /api/v1/auth/token` - Login and get token
- `GET /api/v1/auth/me` - Get current user info
- `POST /api/v1/auth/refresh` - Refresh access token

### Documents
- `POST /api/v1/documents/upload` - Upload document
- `GET /api/v1/documents/` - List documents
- `GET /api/v1/documents/{id}` - Get document
- `DELETE /api/v1/documents/{id}` - Delete document
- `POST /api/v1/documents/{id}/reprocess` - Reprocess document
- `GET /api/v1/documents/{id}/chunks` - Get document chunks

### RAG & Chat
- `POST /api/v1/rag/query` - Query RAG system
- `POST /api/v1/rag/sessions` - Create chat session
- `GET /api/v1/rag/sessions` - List chat sessions
- `GET /api/v1/rag/sessions/{id}` - Get chat session
- `POST /api/v1/rag/sessions/{id}/messages` - Send message
- `GET /api/v1/rag/sessions/{id}/messages` - Get messages
- `DELETE /api/v1/rag/sessions/{id}` - Delete session

## Configuration

Key environment variables (see `.env.example` for complete list):

```env
# Database
DATABASE_URL=postgresql+asyncpg://user:pass@localhost/docai

# Redis
REDIS_URL=redis://localhost:6379/0

# OpenAI
OPENAI_API_KEY=sk-...

# Email (Gmail)
IMAP_SERVER=imap.gmail.com
IMAP_PORT=993
IMAP_USERNAME=your-email@gmail.com
IMAP_PASSWORD=your-app-password

# ChromaDB
CHROMA_PERSIST_DIRECTORY=./data/chroma
```

## Development

### Running Tests
```bash
pytest
pytest --cov=app tests/
```

### Code Formatting
```bash
black app/
isort app/
ruff check app/
```

### Type Checking
```bash
mypy app/
```

## Docker Deployment

```bash
# Build image
docker build -t docai-backend .

# Run container
docker run -p 8000:8000 --env-file .env docai-backend

# Using Docker Compose
docker-compose up -d
```

## Architecture

### Document Processing Pipeline

1. **Upload**: Document uploaded via API
2. **Text Extraction**: PDF/OCR processing
3. **Classification**: LLM-based classification
4. **Entity Extraction**: Named entity recognition
5. **Chunking**: Split into semantic chunks
6. **Embedding**: Generate vector embeddings
7. **Indexing**: Store in ChromaDB

### RAG Query Flow

1. **Query**: User asks question
2. **Retrieval**: Semantic search in vector store
3. **Context Assembly**: Combine relevant chunks
4. **LLM Generation**: Generate answer with sources
5. **Response**: Return answer with attribution

### Multi-Agent Workflow (LangGraph)

The document processing workflow uses LangGraph for orchestration:
- Classification Agent
- Entity Extraction Agent
- Chunking Agent
- Embedding Agent
- Indexing Agent

## Monitoring

- Structured JSON logging to `logs/app.log` and `logs/errors.log`
- LangSmith integration for LLM tracing
- Celery task monitoring

## Security

- JWT authentication with RS256/HS256
- Password hashing with bcrypt
- Role-based access control (RBAC)
- Input validation with Pydantic
- SQL injection prevention via SQLAlchemy ORM

## Performance

- Async/await throughout for I/O operations
- Connection pooling for database
- Redis caching for frequently accessed data
- Background task processing with Celery
- Vector search optimization with HNSW index

## License

MIT

## Support

For issues and questions, please open a GitHub issue.
