#!/bin/bash

# EstateCoin Deployment Configuration Verification Script
# Run this before every deployment to ensure configuration is correct

echo "🔍 ESTATECOIN DEPLOYMENT VERIFICATION"
echo "======================================"
echo ""

# Color codes
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

ERRORS=0

# 1. Check Frontend .env
echo "📁 Checking Frontend Configuration..."
FRONTEND_URL=$(grep "REACT_APP_BACKEND_URL" /app/frontend/.env | cut -d'=' -f2)

if [[ "$FRONTEND_URL" == "https://estatecoin.in/api" ]]; then
    echo -e "${GREEN}✅ Frontend REACT_APP_BACKEND_URL: $FRONTEND_URL${NC}"
else
    echo -e "${RED}❌ Frontend REACT_APP_BACKEND_URL is WRONG: $FRONTEND_URL${NC}"
    echo -e "${YELLOW}   Expected: https://estatecoin.in/api${NC}"
    ERRORS=$((ERRORS + 1))
fi

echo ""

# 2. Check Backend .env
echo "📁 Checking Backend Configuration..."
MONGO_URL=$(grep "MONGO_URL" /app/backend/.env | cut -d'=' -f2)

if [[ "$MONGO_URL" == *"mongodb+srv"* ]] && [[ "$MONGO_URL" == *"cluster0.enz1gpp.mongodb.net"* ]]; then
    echo -e "${GREEN}✅ Backend MONGO_URL: Connected to Atlas${NC}"
else
    echo -e "${RED}❌ Backend MONGO_URL is WRONG or using local MongoDB${NC}"
    echo -e "${YELLOW}   Must use: mongodb+srv://...@cluster0.enz1gpp.mongodb.net/...${NC}"
    ERRORS=$((ERRORS + 1))
fi

FRONTEND_URL_BACKEND=$(grep "^FRONTEND_URL" /app/backend/.env | cut -d'=' -f2 | tr -d '"')
if [[ "$FRONTEND_URL_BACKEND" == "https://estatecoin.in" ]]; then
    echo -e "${GREEN}✅ Backend FRONTEND_URL: $FRONTEND_URL_BACKEND${NC}"
else
    echo -e "${RED}❌ Backend FRONTEND_URL is WRONG: $FRONTEND_URL_BACKEND${NC}"
    echo -e "${YELLOW}   Expected: https://estatecoin.in${NC}"
    ERRORS=$((ERRORS + 1))
fi

echo ""

# 3. Check for hardcoded URLs in frontend
echo "🔍 Checking for Hardcoded URLs in Frontend..."
HARDCODED_FRONTEND=$(grep -r "tokenpush\|token-estate\|mongodb://localhost" /app/frontend/src --include="*.js" --include="*.jsx" 2>/dev/null | wc -l)

if [[ "$HARDCODED_FRONTEND" -eq 0 ]]; then
    echo -e "${GREEN}✅ No hardcoded URLs found in frontend${NC}"
else
    echo -e "${RED}❌ Found $HARDCODED_FRONTEND hardcoded URLs in frontend${NC}"
    echo -e "${YELLOW}   Run: grep -r 'tokenpush\|token-estate' /app/frontend/src${NC}"
    ERRORS=$((ERRORS + 1))
fi

echo ""

# 4. Check for hardcoded MongoDB URLs in backend (excluding fallbacks in utility scripts)
echo "🔍 Checking for Hardcoded MongoDB URLs in Backend..."
HARDCODED_BACKEND=$(grep -r "mongodb://localhost\|mongodb://127.0.0.1" /app/backend/server.py 2>/dev/null | grep -v "os.environ.get\|os.getenv" | wc -l)

if [[ "$HARDCODED_BACKEND" -eq 0 ]]; then
    echo -e "${GREEN}✅ No hardcoded MongoDB URLs found in server.py${NC}"
else
    echo -e "${RED}❌ Found $HARDCODED_BACKEND hardcoded MongoDB URLs in server.py${NC}"
    echo -e "${YELLOW}   Run: grep 'mongodb://localhost' /app/backend/server.py${NC}"
    ERRORS=$((ERRORS + 1))
fi

echo ""

# 5. Check CORS configuration
echo "🔍 Checking Backend CORS Configuration..."
if grep -q "https://estatecoin.in" /app/backend/server.py; then
    echo -e "${GREEN}✅ CORS allows estatecoin.in${NC}"
else
    echo -e "${RED}❌ CORS does not allow estatecoin.in${NC}"
    ERRORS=$((ERRORS + 1))
fi

echo ""

# 6. Check Service Worker version
echo "🔍 Checking Service Worker Version..."
SW_VERSION=$(grep "SW_VERSION" /app/frontend/public/firebase-messaging-sw.js | cut -d"'" -f2)
echo -e "${GREEN}ℹ️  Current Service Worker Version: $SW_VERSION${NC}"

echo ""

# Final Summary
echo "======================================"
if [[ $ERRORS -eq 0 ]]; then
    echo -e "${GREEN}✅ ALL CHECKS PASSED!${NC}"
    echo -e "${GREEN}✅ Configuration is ready for deployment${NC}"
    echo ""
    echo "Next steps:"
    echo "1. Click 'Deploy' button"
    echo "2. Update DNS to point estatecoin.in to new deployment"
    echo "3. Wait for DNS propagation"
    echo "4. Test at https://estatecoin.in"
    exit 0
else
    echo -e "${RED}❌ FOUND $ERRORS ERROR(S)${NC}"
    echo -e "${YELLOW}⚠️  FIX ERRORS BEFORE DEPLOYING${NC}"
    echo ""
    echo "Review: /app/DEPLOYMENT_CONFIG.md"
    exit 1
fi
