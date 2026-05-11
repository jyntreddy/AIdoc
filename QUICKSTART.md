# AI Document Intelligence Platform - Quick Start Guide

## 🚀 Quick Start (5 minutes)

### Prerequisites
- Docker & Docker Compose
- OpenAI API key

### Step 1: Clone and Configure

```bash
# Navigate to the project
cd ai-document-intelligence-platform

# Copy environment file
cp backend/.env.example backend/.env

# Edit backend/.env and add your OpenAI API key:
# OPENAI_API_KEY=sk-your-key-here
```

### Step 2: Start Services

```bash
# Start all services with Docker Compose
docker-compose up -d

# View logs
docker-compose logs -f backend
```

### Step 3: Access the Platform

- **API Documentation**: http://localhost:8000/api/docs
- **Frontend**: http://localhost:3000
- **Health Check**: http://localhost:8000/health

### Step 4: Create a User

```bash
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "admin@example.com",
    "password": "securepassword123",
    "full_name": "Admin User",
    "role": "admin"
  }'
```

### Step 5: Login

```bash
curl -X POST http://localhost:8000/api/v1/auth/token \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=admin@example.com&password=securepassword123"
```

Copy the `access_token` from the response.

### Step 6: Upload a Document

```bash
# Replace YOUR_TOKEN with the access token from Step 5
curl -X POST http://localhost:8000/api/v1/documents/upload \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -F "file=@/path/to/your/document.pdf"
```

The document will be:
1. Uploaded and stored
2. Queued for processing
3. Text extracted (PDF/OCR)
4. Classified by AI
5. Chunked and embedded
6. Indexed in vector store

### Step 7: Query with RAG

```bash
curl -X POST http://localhost:8000/api/v1/rag/query \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "question": "What is this document about?",
    "top_k": 5
  }'
```

## 📊 Architecture Overview

```
┌─────────────┐      ┌──────────────┐      ┌─────────────┐
│   Frontend  │─────▶│   Backend    │─────▶│  PostgreSQL │
│  (React)    │      │  (FastAPI)   │      │             │
└─────────────┘      └──────────────┘      └─────────────┘
                            │
                            ├─────▶ ChromaDB (Vector Store)
                            │
                            ├─────▶ Redis (Cache/Queue)
                            │
                            └─────▶ Celery Workers
```

## 🔧 Services

| Service | Port | Description |
|---------|------|-------------|
| Backend API | 8000 | FastAPI REST API |
| Frontend | 3000 | React UI |
| PostgreSQL | 5432 | Main database |
| Redis | 6379 | Cache & message broker |
| Worker | - | Celery background tasks |
| Beat | - | Periodic task scheduler |

## 📦 What's Included

### Backend Features
- ✅ Gmail IMAP email integration
- ✅ PDF text extraction (PyMuPDF)
- ✅ OCR for scanned documents (Tesseract)
- ✅ LLM document classification (GPT-4)
- ✅ Named entity extraction
- ✅ Vector embeddings (OpenAI)
- ✅ Semantic search (ChromaDB)
- ✅ RAG question answering
- ✅ LangGraph multi-agent workflows
- ✅ JWT authentication
- ✅ Celery async task processing
- ✅ Structured logging

### API Endpoints

**Authentication** (`/api/v1/auth`)
- POST `/register` - Create account
- POST `/token` - Login
- GET `/me` - User info
- POST `/refresh` - Refresh token

**Documents** (`/api/v1/documents`)
- POST `/upload` - Upload document
- GET `/` - List documents
- GET `/{id}` - Get document
- DELETE `/{id}` - Delete document
- POST `/{id}/reprocess` - Reprocess
- GET `/{id}/chunks` - Get chunks

**RAG & Chat** (`/api/v1/rag`)
- POST `/query` - Query RAG system
- POST `/sessions` - Create chat session
- GET `/sessions` - List sessions
- POST `/sessions/{id}/messages` - Send message
- GET `/sessions/{id}/messages` - Get messages

## 🔐 Security

- JWT token authentication
- Password hashing (bcrypt)
- Role-based access control
- CORS protection
- Input validation (Pydantic)
- SQL injection protection (SQLAlchemy ORM)

## 📝 Development Commands

```bash
# View all container logs
docker-compose logs -f

# View specific service logs
docker-compose logs -f backend
docker-compose logs -f worker

# Restart a service
docker-compose restart backend

# Stop all services
docker-compose down

# Stop and remove volumes
docker-compose down -v

# Rebuild containers
docker-compose up -d --build
```

## 🐛 Troubleshooting

### Backend won't start
```bash
# Check logs
docker-compose logs backend

# Common issues:
# 1. Missing OPENAI_API_KEY in .env
# 2. Database connection issues
# 3. Port 8000 already in use
```

### Database connection errors
```bash
# Reset database
docker-compose down -v
docker-compose up -d postgres
# Wait 10 seconds
docker-compose up -d backend
```

### Worker not processing tasks
```bash
# Check worker logs
docker-compose logs worker

# Restart worker
docker-compose restart worker
```

## 📚 Next Steps

1. **Configure Email Sync**
   - Update IMAP settings in `.env`
   - Test email fetching

2. **Customize Processing**
   - Modify classification categories
   - Adjust chunking parameters
   - Tune embedding models

3. **Scale Up**
   - Add more Celery workers
   - Configure load balancer
   - Set up monitoring

4. **Production Deployment**
   - Use Kubernetes (configs in `infrastructure/kubernetes/`)
   - Set up Terraform (configs in `infrastructure/terraform/`)
   - Configure CI/CD pipeline

## 🔗 Useful Links

- API Documentation: http://localhost:8000/api/docs
- ReDoc: http://localhost:8000/api/redoc
- OpenAPI Spec: http://localhost:8000/api/openapi.json

## 📧 Support

For issues and questions:
1. Check logs: `docker-compose logs -f`
2. Review documentation
3. Open GitHub issue

## 📄 License

MIT
