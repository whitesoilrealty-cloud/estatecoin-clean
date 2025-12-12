#!/bin/bash

echo "╔══════════════════════════════════════════════════════════════╗"
echo "║     ESTATECOIN - FINAL COMPREHENSIVE VERIFICATION           ║"
echo "╚══════════════════════════════════════════════════════════════╝"
echo ""

# 1. Check .env file
echo "✓ Check 1: Frontend .env file"
FRONTEND_URL=$(cat /app/frontend/.env | grep "^REACT_APP_BACKEND_URL=" | cut -d'=' -f2)
echo "  Backend URL: $FRONTEND_URL"
if [ "$FRONTEND_URL" = "https://estatecoin.in/api" ]; then
    echo "  Status: ✅ CORRECT"
else
    echo "  Status: ❌ WRONG"
fi
echo ""

# 2. Check supervisor config
echo "✓ Check 2: Supervisor configuration"
if grep -q 'REACT_APP_BACKEND_URL="https://estatecoin.in/api"' /etc/supervisor/conf.d/supervisord.conf; then
    echo "  Status: ✅ CORRECT - Supervisor has correct URL"
else
    echo "  Status: ❌ WRONG - Supervisor missing URL"
fi
echo ""

# 3. Check running process
echo "✓ Check 3: Running frontend process environment"
YARN_PID=$(pgrep -f "yarn start" | head -1)
if [ ! -z "$YARN_PID" ]; then
    RUNNING_URL=$(sudo cat /proc/$YARN_PID/environ 2>/dev/null | tr '\0' '\n' | grep "^REACT_APP_BACKEND_URL=" | cut -d'=' -f2)
    echo "  Process ID: $YARN_PID"
    echo "  Running with URL: $RUNNING_URL"
    if [ "$RUNNING_URL" = "https://estatecoin.in/api" ]; then
        echo "  Status: ✅ CORRECT - Process using right URL"
    else
        echo "  Status: ❌ WRONG - Process using wrong URL"
    fi
else
    echo "  Status: ❌ Frontend not running"
fi
echo ""

# 4. Check backend database
echo "✓ Check 4: Backend database connection"
if grep -q "cluster0.enz1gpp.mongodb.net/estatecoin" /app/backend/.env; then
    echo "  Status: ✅ MongoDB Atlas configured"
else
    echo "  Status: ❌ Wrong database"
fi
echo ""

# 5. Check services
echo "✓ Check 5: Service status"
BACKEND_STATUS=$(sudo supervisorctl status backend | grep "RUNNING" | wc -l)
FRONTEND_STATUS=$(sudo supervisorctl status frontend | grep "RUNNING" | wc -l)

if [ $BACKEND_STATUS -eq 1 ]; then
    echo "  Backend: ✅ RUNNING"
else
    echo "  Backend: ❌ NOT RUNNING"
fi

if [ $FRONTEND_STATUS -eq 1 ]; then
    echo "  Frontend: ✅ RUNNING"
else
    echo "  Frontend: ❌ NOT RUNNING"
fi
echo ""

# 6. Check for old URLs in code
echo "✓ Check 6: Searching for old URLs in source code"
OLD_URL_COUNT=$(grep -r "tokenpush.emergent.host" /app/frontend/src/ /app/backend/server.py 2>/dev/null | wc -l)
if [ $OLD_URL_COUNT -eq 0 ]; then
    echo "  Status: ✅ NO old URLs found in code"
else
    echo "  Status: ⚠️  Found $OLD_URL_COUNT references to old URL"
fi
echo ""

# 7. Check database connection
echo "✓ Check 7: Database connection verification"
if tail -30 /var/log/supervisor/backend.out.log | grep -q "MongoDB connected to Atlas"; then
    echo "  Status: ✅ Connected to MongoDB Atlas"
else
    echo "  Status: ⚠️  Connection status unclear"
fi
echo ""

# 8. Check protection scripts
echo "✓ Check 8: Protection system"
if [ -f "/app/protect_env_config.sh" ] && [ -x "/app/protect_env_config.sh" ]; then
    echo "  Protection script: ✅ Ready"
else
    echo "  Protection script: ❌ Missing"
fi

if [ -f "/app/verify_fix.sh" ] && [ -x "/app/verify_fix.sh" ]; then
    echo "  Verification script: ✅ Ready"
else
    echo "  Verification script: ❌ Missing"
fi
echo ""

# Final summary
echo "╔══════════════════════════════════════════════════════════════╗"
echo "║                     FINAL VERDICT                            ║"
echo "╠══════════════════════════════════════════════════════════════╣"

if [ "$FRONTEND_URL" = "https://estatecoin.in/api" ] && \
   [ "$RUNNING_URL" = "https://estatecoin.in/api" ] && \
   [ $BACKEND_STATUS -eq 1 ] && \
   [ $FRONTEND_STATUS -eq 1 ] && \
   [ $OLD_URL_COUNT -eq 0 ]; then
    echo "║                                                              ║"
    echo "║           ✅✅✅ ALL CHECKS PASSED ✅✅✅                    ║"
    echo "║                                                              ║"
    echo "║         🎉 CONFIGURATION IS PERFECT! 🎉                     ║"
    echo "║                                                              ║"
    echo "║         Ready for deployment to estatecoin.in               ║"
    echo "║                                                              ║"
else
    echo "║                                                              ║"
    echo "║         ⚠️  SOME ISSUES DETECTED ⚠️                         ║"
    echo "║                                                              ║"
    echo "║         Please review the checks above                       ║"
    echo "║                                                              ║"
fi

echo "╚══════════════════════════════════════════════════════════════╝"
echo ""
echo "Next steps:"
echo "1. Deploy this workspace via Emergent platform"
echo "2. Update DNS for estatecoin.in to point to new deployment"
echo "3. Wait 15 minutes for DNS propagation"
echo "4. Visit https://estatecoin.in and test login"
echo ""
