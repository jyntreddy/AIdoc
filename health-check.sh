#!/bin/bash

# Health Check Script for AI Document Intelligence Platform

echo "🏥 Checking system health..."
echo ""

# Colors
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

# Check backend
echo -n "Backend API (port 8000): "
if curl -s http://localhost:8000/health > /dev/null 2>&1; then
    echo -e "${GREEN}✅ Online${NC}"
    BACKEND_STATUS=$(curl -s http://localhost:8000/health | python3 -m json.tool 2>/dev/null || echo "Response received")
    echo -e "${BLUE}   $BACKEND_STATUS${NC}"
else
    echo -e "${RED}❌ Offline${NC}"
    echo -e "${YELLOW}   Tip: Start with 'docker-compose up' or 'cd backend && python app/main.py'${NC}"
fi

echo ""

# Check frontend
echo -n "Frontend (port 3000): "
if curl -s http://localhost:3000 > /dev/null 2>&1; then
    echo -e "${GREEN}✅ Online${NC}"
else
    echo -e "${RED}❌ Offline${NC}"
    echo -e "${YELLOW}   Tip: Start with 'cd docai---the-future-of-intelligence && npm run dev'${NC}"
fi

echo ""

# Check database
echo -n "PostgreSQL (port 5432): "
if nc -z localhost 5432 2>/dev/null; then
    echo -e "${GREEN}✅ Running${NC}"
else
    echo -e "${YELLOW}⚠️  Not detected${NC}"
    echo -e "${BLUE}   (Optional - needed for full functionality)${NC}"
fi

echo ""

# Check Redis
echo -n "Redis (port 6379): "
if nc -z localhost 6379 2>/dev/null; then
    echo -e "${GREEN}✅ Running${NC}"
else
    echo -e "${YELLOW}⚠️  Not detected${NC}"
    echo -e "${BLUE}   (Optional - needed for caching)${NC}"
fi

echo ""

# Check environment files
echo "Environment files:"
if [ -f "backend/.env" ]; then
    echo -e "${GREEN}✅${NC} backend/.env exists"
else
    echo -e "${RED}❌${NC} backend/.env missing (copy from backend/.env.example)"
fi

if [ -f "docai---the-future-of-intelligence/.env" ]; then
    echo -e "${GREEN}✅${NC} frontend/.env exists"
else
    echo -e "${RED}❌${NC} frontend/.env missing (copy from docai---the-future-of-intelligence/.env.example)"
fi

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "📊 Quick Links:"
echo "   Frontend:  ${BLUE}http://localhost:3000${NC}"
echo "   Backend:   ${BLUE}http://localhost:8000${NC}"
echo "   API Docs:  ${BLUE}http://localhost:8000/docs${NC}"
echo ""
