# Frontend and Backend Integration Guide

## 🎯 Overview

Your AI Document Intelligence Platform now has a fully integrated frontend and backend architecture:

- **Backend**: FastAPI (Python) - Port 8000
- **Frontend**: React + Vite - Port 3000
- **Database**: PostgreSQL - Port 5432
- **Cache**: Redis - Port 6379

## 🚀 Quick Start

### Option 1: Docker Compose (Recommended)

```bash
# Copy environment files
cp backend/.env.example backend/.env
cp docai---the-future-of-intelligence/.env.example docai---the-future-of-intelligence/.env

# Edit .env files with your API keys
# Then start all services
docker-compose up --build
```

Access:
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/docs

### Option 2: Manual Setup

#### Backend Setup
```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Copy and configure environment
cp .env.example .env
# Edit .env with your configuration

# Run the backend
cd app
python main.py
```

Backend will run on: http://localhost:8000

#### Frontend Setup
```bash
cd docai---the-future-of-intelligence

# Install dependencies
npm install

# Copy and configure environment
cp .env.example .env
# Add VITE_API_URL=http://localhost:8000

# Run the frontend
npm run dev
```

Frontend will run on: http://localhost:3000

## 📡 API Integration

### Using the API Client

The frontend includes a ready-to-use API client in `src/lib/api.ts`:

```typescript
import { apiClient, useApi } from '@/src/lib/api';

// In a React component
function MyComponent() {
  const { data, loading, error } = useApi(
    () => apiClient.getDocuments(),
    []
  );

  if (loading) return <div>Loading...</div>;
  if (error) return <div>Error: {error}</div>;
  
  return <div>{/* Use data */}</div>;
}
```

### Available API Methods

- `apiClient.healthCheck()` - Check backend health
- `apiClient.getDocuments()` - Fetch all documents
- `apiClient.uploadDocument(file)` - Upload a document
- `apiClient.getAnalytics()` - Get analytics data

### Making Direct API Calls

```typescript
// GET request
const response = await fetch('http://localhost:8000/api/documents');
const data = await response.json();

// POST request with file
const formData = new FormData();
formData.append('file', file);
const response = await fetch('http://localhost:8000/api/documents/upload', {
  method: 'POST',
  body: formData,
});
```

## 🔧 Configuration

### Backend Environment Variables

Edit `backend/.env`:
```bash
ENVIRONMENT=development
DATABASE_URL=postgresql://docai:docai@localhost:5432/docai
REDIS_URL=redis://localhost:6379
OPENAI_API_KEY=your-key-here
GEMINI_API_KEY=your-key-here
CORS_ORIGINS=http://localhost:3000
```

### Frontend Environment Variables

Edit `docai---the-future-of-intelligence/.env`:
```bash
VITE_API_URL=http://localhost:8000
GEMINI_API_KEY=your-gemini-api-key
VITE_ENABLE_ANALYTICS=true
```

## 🔌 API Endpoints

### Core Endpoints

- `GET /` - API info
- `GET /health` - Health check
- `GET /api/documents` - List documents
- `POST /api/documents/upload` - Upload document
- `GET /api/analytics` - Get analytics data

### API Documentation

Visit http://localhost:8000/docs for interactive API documentation (Swagger UI)

## 🌐 CORS Configuration

The backend is configured to accept requests from:
- http://localhost:3000 (Vite dev server)
- http://localhost:5173 (Alternative Vite port)

To add more origins, update `backend/app/main.py`:

```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://your-production-domain.com",
    ],
    ...
)
```

## 🐛 Troubleshooting

### Backend won't start
- Check Python version (requires 3.11+)
- Verify all environment variables are set
- Check if port 8000 is available

### Frontend can't connect to backend
- Ensure backend is running on port 8000
- Check `VITE_API_URL` in frontend `.env`
- Verify CORS settings in backend
- Check browser console for errors

### Database connection issues
- Ensure PostgreSQL is running
- Verify DATABASE_URL in `.env`
- Check database credentials

## 📝 Next Steps

1. ✅ Add authentication/authorization
2. ✅ Implement file upload handling
3. ✅ Add document processing logic
4. ✅ Set up database models and migrations
5. ✅ Implement RAG (Retrieval Augmented Generation)
6. ✅ Add real-time updates with WebSockets
7. ✅ Deploy to production

## 🔒 Security Notes

- Never commit `.env` files to version control
- Use strong SECRET_KEY in production
- Configure proper CORS origins for production
- Use HTTPS in production
- Implement rate limiting
- Add authentication middleware

## 📚 Additional Resources

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [Vite Documentation](https://vitejs.dev/)
- [React Documentation](https://react.dev/)
