#!/bin/bash

echo "╔════════════════════════════════════════════════════════════╗"
echo "║        ESTATECOIN CONFIGURATION VERIFICATION              ║"
echo "╚════════════════════════════════════════════════════════════╝"
echo ""

PASS=0
FAIL=0

# Check 1: Frontend URL
echo "🔍 Check 1: Frontend Backend URL"
FRONTEND_URL=$(grep "^REACT_APP_BACKEND_URL=" /app/frontend/.env | cut -d'=' -f2)
if [ "$FRONTEND_URL" = "https://estatecoin.in/api" ]; then
    echo "   ✅ PASS: $FRONTEND_URL"
    ((PASS++))
else
    echo "   ❌ FAIL: $FRONTEND_URL (Expected: https://estatecoin.in/api)"
    ((FAIL++))
fi
echo ""

# Check 2: Backend Database
echo "🔍 Check 2: Backend Database Connection"
if grep -q "cluster0.enz1gpp.mongodb.net/estatecoin" /app/backend/.env; then
    echo "   ✅ PASS: MongoDB Atlas configured"
    ((PASS++))
else
    echo "   ❌ FAIL: MongoDB Atlas not found"
    ((FAIL++))
fi
echo ""

# Check 3: No old URLs in frontend code
echo "🔍 Check 3: No Old URLs in Frontend Code"
if grep -r "tokenpush.emergent.host" /app/frontend/src/ 2>/dev/null; then
    echo "   ❌ FAIL: Old URLs found in frontend"
    ((FAIL++))
else
    echo "   ✅ PASS: No old URLs in frontend"
    ((PASS++))
fi
echo ""

# Check 4: No old URLs in backend code
echo "🔍 Check 4: No Old URLs in Backend Code"
if grep "tokenpush.emergent.host" /app/backend/server.py 2>/dev/null; then
    echo "   ❌ FAIL: Old URLs found in backend"
    ((FAIL++))
else
    echo "   ✅ PASS: No old URLs in backend"
    ((PASS++))
fi
echo ""

# Check 5: Backend service running
echo "🔍 Check 5: Backend Service Status"
if sudo supervisorctl status backend | grep -q "RUNNING"; then
    echo "   ✅ PASS: Backend is running"
    ((PASS++))
else
    echo "   ❌ FAIL: Backend is not running"
    ((FAIL++))
fi
echo ""

# Check 6: Frontend service running
echo "🔍 Check 6: Frontend Service Status"
if sudo supervisorctl status frontend | grep -q "RUNNING"; then
    echo "   ✅ PASS: Frontend is running"
    ((PASS++))
else
    echo "   ❌ FAIL: Frontend is not running"
    ((FAIL++))
fi
echo ""

# Check 7: Database connection
echo "🔍 Check 7: Database Connection"
if tail -50 /var/log/supervisor/backend.out.log | grep -q "MongoDB connected to Atlas"; then
    echo "   ✅ PASS: Connected to MongoDB Atlas"
    ((PASS++))
else
    echo "   ❌ FAIL: Not connected to MongoDB Atlas"
    ((FAIL++))
fi
echo ""

# Check 8: Protection script exists
echo "🔍 Check 8: Protection Script"
if [ -f "/app/protect_env_config.sh" ] && [ -x "/app/protect_env_config.sh" ]; then
    echo "   ✅ PASS: Protection script ready"
    ((PASS++))
else
    echo "   ❌ FAIL: Protection script missing or not executable"
    ((FAIL++))
fi
echo ""

# Final Summary
echo "╔════════════════════════════════════════════════════════════╗"
echo "║                    VERIFICATION RESULTS                    ║"
echo "╠════════════════════════════════════════════════════════════╣"
printf "║  ✅ PASSED: %-3d tests                                     ║\n" $PASS
printf "║  ❌ FAILED: %-3d tests                                     ║\n" $FAIL
echo "╠════════════════════════════════════════════════════════════╣"

if [ $FAIL -eq 0 ]; then
    echo "║  STATUS: ✅ ALL CHECKS PASSED - READY FOR DEPLOYMENT     ║"
    echo "╚════════════════════════════════════════════════════════════╝"
    exit 0
else
    echo "║  STATUS: ❌ SOME CHECKS FAILED - NEEDS ATTENTION          ║"
    echo "╚════════════════════════════════════════════════════════════╝"
    exit 1
fi
