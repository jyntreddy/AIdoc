# 🚀 AI Document Intelligence Platform

A full-stack AI-powered document processing and intelligence platform with a modern React frontend and FastAPI backend.

## ✨ Features

- 📄 **Document Processing**: Upload and process various document types
- 🤖 **AI-Powered Analysis**: Leverage AI/ML for intelligent document understanding
- 📊 **Analytics Dashboard**: Real-time metrics and insights
- 🔍 **Smart Search**: Find information across all your documents
- 🎨 **Modern UI**: Beautiful 3D interface with smooth animations
- 🔐 **Secure**: Built with security best practices

## 🏗️ Architecture

```
┌─────────────────┐      ┌─────────────────┐      ┌─────────────────┐
│   React + Vite  │─────▶│  FastAPI + ML   │─────▶│   PostgreSQL    │
│   Frontend      │◀─────│   Backend       │      │   Database      │
│   (Port 3000)   │      │   (Port 8000)   │      │   (Port 5432)   │
└─────────────────┘      └─────────────────┘      └─────────────────┘
                                │
                                ▼
                         ┌─────────────────┐
                         │      Redis      │
                         │   (Port 6379)   │
                         └─────────────────┘
```

## 🚀 Quick Start

### Prerequisites

- Docker & Docker Compose (recommended)
- OR Python 3.11+ and Node.js 20+ (for manual setup)

### One-Command Setup (Docker)

```bash
./setup.sh
```

This will:
1. Create environment files
2. Prompt for API keys
3. Start all services with Docker Compose

### Manual Setup

See [INTEGRATION.md](INTEGRATION.md) for detailed manual setup instructions.

## 📡 Access Points

Once running, access:

- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs
- **Database**: localhost:5432

## 🔧 Configuration

### Backend Environment (.env)

```bash
cp backend/.env.example backend/.env
# Edit backend/.env with your settings
```

Required variables:
- `OPENAI_API_KEY` - Your OpenAI API key
- `GEMINI_API_KEY` - Your Google Gemini API key
- `SECRET_KEY` - Secret key for JWT tokens

### Frontend Environment (.env)

```bash
cp docai---the-future-of-intelligence/.env.example docai---the-future-of-intelligence/.env
# Edit .env with your settings
```

Required variables:
- `VITE_API_URL` - Backend API URL (default: http://localhost:8000)
- `GEMINI_API_KEY` - Your Google Gemini API key

## 📚 Documentation

- [Integration Guide](INTEGRATION.md) - Detailed setup and API integration
- [API Documentation](http://localhost:8000/docs) - Interactive API docs (when running)

## 🛠️ Development

### Backend Development

```bash
cd backend
source venv/bin/activate
cd app
python main.py
```

Backend runs on http://localhost:8000

### Frontend Development

```bash
cd docai---the-future-of-intelligence
npm run dev
```

Frontend runs on http://localhost:3000

### Running Tests

```bash
# Backend tests
cd backend
pytest

# Frontend tests
cd docai---the-future-of-intelligence
npm test
```

## 📦 Project Structure

```
ai-document-intelligence-platform/
├── backend/                    # FastAPI backend
│   ├── app/
│   │   ├── main.py            # FastAPI application
│   │   ├── api/               # API routes
│   │   ├── core/              # Core functionality
│   │   ├── db/                # Database models
│   │   ├── ml/                # ML models
│   │   ├── rag/               # RAG implementation
│   │   └── services/          # Business logic
│   └── requirements.txt       # Python dependencies
├── docai---the-future-of-intelligence/  # React frontend
│   ├── src/
│   │   ├── components/        # React components
│   │   ├── lib/
│   │   │   └── api.ts        # API client
│   │   └── App.tsx           # Main app
│   └── package.json          # Node dependencies
├── infrastructure/            # Docker & deployment
│   ├── docker/               # Dockerfiles
│   ├── kubernetes/           # K8s configs
│   └── terraform/            # Infrastructure as Code
├── data/                     # Data storage
├── models/                   # ML models
├── docker-compose.yml        # Docker Compose config
└── setup.sh                  # Quick setup script
```

## 🔌 API Integration

The frontend includes a ready-to-use API client:

```typescript
import { apiClient, useApi } from '@/src/lib/api';

// In a React component
function MyComponent() {
  const { data, loading, error } = useApi(
    () => apiClient.getDocuments(),
    []
  );

  // ... use the data
}
```

See [ApiExample.tsx](docai---the-future-of-intelligence/src/components/ApiExample.tsx) for a complete example.

## 🐳 Docker Commands

```bash
# Start all services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop all services
docker-compose down

# Rebuild and restart
docker-compose up -d --build

# View specific service logs
docker-compose logs -f backend
docker-compose logs -f frontend
```

## 🔒 Security Notes

- Never commit `.env` files
- Use strong `SECRET_KEY` in production
- Configure CORS properly for production
- Use HTTPS in production
- Implement rate limiting
- Add authentication middleware

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Run tests
5. Submit a pull request

## 📝 License

This project is licensed under the MIT License.

## 🆘 Troubleshooting

### Backend won't start
- Check Python version: `python --version` (needs 3.11+)
- Verify environment variables in `backend/.env`
- Check if port 8000 is available: `lsof -i :8000`

### Frontend can't connect
- Ensure backend is running: `curl http://localhost:8000/health`
- Check `VITE_API_URL` in frontend `.env`
- Verify CORS settings in `backend/app/main.py`

### Docker issues
- Check Docker is running: `docker ps`
- Free up space: `docker system prune`
- Check logs: `docker-compose logs`

For more help, see [INTEGRATION.md](INTEGRATION.md).

---

Built with ❤️ using FastAPI, React, and AI
