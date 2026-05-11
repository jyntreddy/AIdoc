#!/bin/bash

# AI Document Intelligence Platform - Setup Script

set -e

echo "🚀 Setting up AI Document Intelligence Platform..."
echo ""

# Colors for output
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    echo "${YELLOW}⚠️  Docker is not installed. Please install Docker first.${NC}"
    exit 1
fi

# Check if Docker Compose is installed
if ! command -v docker-compose &> /dev/null; then
    echo "${YELLOW}⚠️  Docker Compose is not installed. Please install Docker Compose first.${NC}"
    exit 1
fi

echo "${BLUE}📋 Creating environment files...${NC}"

# Backend .env
if [ ! -f "backend/.env" ]; then
    cp backend/.env.example backend/.env
    echo "${GREEN}✅ Created backend/.env${NC}"
else
    echo "${YELLOW}⚠️  backend/.env already exists, skipping...${NC}"
fi

# Frontend .env
if [ ! -f "docai---the-future-of-intelligence/.env" ]; then
    cp docai---the-future-of-intelligence/.env.example docai---the-future-of-intelligence/.env
    echo "${GREEN}✅ Created docai---the-future-of-intelligence/.env${NC}"
else
    echo "${YELLOW}⚠️  Frontend .env already exists, skipping...${NC}"
fi

echo ""
echo "${BLUE}🔑 Please update your API keys in the .env files:${NC}"
echo "   - backend/.env (OPENAI_API_KEY, GEMINI_API_KEY, SECRET_KEY)"
echo "   - docai---the-future-of-intelligence/.env (GEMINI_API_KEY)"
echo ""
read -p "Have you updated the API keys? (y/n) " -n 1 -r
echo ""

if [[ ! $REPLY =~ ^[Yy]$ ]]; then
    echo "${YELLOW}⚠️  Please update the API keys and run this script again.${NC}"
    exit 1
fi

echo ""
echo "${BLUE}🐳 Starting Docker containers...${NC}"
docker-compose up -d --build

echo ""
echo "${GREEN}✅ Setup complete!${NC}"
echo ""
echo "📡 Services are running at:"
echo "   - Frontend: ${BLUE}http://localhost:3000${NC}"
echo "   - Backend API: ${BLUE}http://localhost:8000${NC}"
echo "   - API Docs: ${BLUE}http://localhost:8000/docs${NC}"
echo ""
echo "📊 To view logs:"
echo "   docker-compose logs -f"
echo ""
echo "🛑 To stop all services:"
echo "   docker-compose down"
echo ""
echo "🔄 To restart services:"
echo "   docker-compose restart"
echo ""
