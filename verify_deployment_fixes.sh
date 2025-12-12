#!/bin/bash

echo "==================================="
echo "Deployment Fixes Verification"
echo "==================================="
echo ""

# Check .yarnrc
echo "1. Checking .yarnrc configuration..."
if [ -f /app/frontend/.yarnrc ]; then
    echo "✅ .yarnrc exists"
    grep -q "network-retry" /app/frontend/.yarnrc && echo "  ✅ Network retry configured" || echo "  ❌ Network retry missing"
    grep -q "network-timeout" /app/frontend/.yarnrc && echo "  ✅ Network timeout configured" || echo "  ❌ Network timeout missing"
else
    echo "❌ .yarnrc missing"
fi
echo ""

# Check .npmrc
echo "2. Checking .npmrc configuration..."
if [ -f /app/frontend/.npmrc ]; then
    echo "✅ .npmrc exists"
    grep -q "fetch-retries" /app/frontend/.npmrc && echo "  ✅ Fetch retries configured" || echo "  ❌ Fetch retries missing"
else
    echo "❌ .npmrc missing"
fi
echo ""

# Check .env
echo "3. Checking .env configuration..."
if [ -f /app/frontend/.env ]; then
    echo "✅ .env exists"
    if grep -q "^REACT_APP_BACKEND_URL=$" /app/frontend/.env; then
        echo "  ✅ REACT_APP_BACKEND_URL set to empty (dynamic detection enabled)"
    elif grep -q "^#.*REACT_APP_BACKEND_URL" /app/frontend/.env; then
        echo "  ⚠️  REACT_APP_BACKEND_URL is commented out"
    else
        echo "  ℹ️  REACT_APP_BACKEND_URL has a value set"
    fi
else
    echo "❌ .env missing"
fi
echo ""

# Check .env.production
echo "4. Checking .env.production..."
if [ -f /app/frontend/.env.production ]; then
    echo "✅ .env.production exists"
    grep -q "GENERATE_SOURCEMAP=false" /app/frontend/.env.production && echo "  ✅ Sourcemap disabled for production" || echo "  ⚠️  Sourcemap setting missing"
else
    echo "⚠️  .env.production missing (optional)"
fi
echo ""

# Check yarn.lock
echo "5. Checking yarn.lock..."
if [ -f /app/frontend/yarn.lock ]; then
    SIZE=$(du -h /app/frontend/yarn.lock | cut -f1)
    echo "✅ yarn.lock exists (${SIZE})"
    MODIFIED=$(stat -c %y /app/frontend/yarn.lock 2>/dev/null | cut -d' ' -f1)
    echo "  Last modified: ${MODIFIED}"
else
    echo "❌ yarn.lock missing"
fi
echo ""

# Check backend .env for CORS
echo "6. Checking backend CORS configuration..."
if [ -f /app/backend/.env ]; then
    if grep -q "estatecoin.in" /app/backend/.env; then
        echo "✅ CORS includes production domain"
    else
        echo "⚠️  estatecoin.in not in CORS"
    fi
    if grep -q "tokenpush.emergent.host" /app/backend/.env; then
        echo "✅ CORS includes preview domain (required for deployment)"
    else
        echo "⚠️  tokenpush.emergent.host not in CORS"
    fi
else
    echo "❌ backend/.env missing"
fi
echo ""

# Check for hardcoded URLs
echo "7. Checking for hardcoded URLs in main files..."
HARDCODED=$(grep -r "https://tokenpush" /app/frontend/src 2>/dev/null | wc -l)
if [ "$HARDCODED" -eq 0 ]; then
    echo "✅ No hardcoded tokenpush URLs in frontend/src"
else
    echo "⚠️  Found $HARDCODED hardcoded tokenpush references"
fi
echo ""

# Summary
echo "==================================="
echo "Summary"
echo "==================================="
echo ""
echo "✅ = Passed"
echo "⚠️  = Warning (may need attention)"
echo "❌ = Failed (must fix)"
echo ""
echo "Deployment readiness: Check items above"
echo ""
