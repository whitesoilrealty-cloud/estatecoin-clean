#!/bin/bash

# EstateCoin Environment Protection Script
# This script ensures the correct backend URL is ALWAYS set

FRONTEND_ENV="/app/frontend/.env"
SUPERVISOR_CONF="/etc/supervisor/conf.d/supervisord.conf"
CORRECT_BACKEND_URL="https://estatecoin.in/api"

echo "🔒 Protecting EstateCoin Configuration..."

NEEDS_FIX=0

# Check if frontend .env exists
if [ ! -f "$FRONTEND_ENV" ]; then
    echo "❌ Error: $FRONTEND_ENV not found!"
    exit 1
fi

# Check 1: Frontend .env file
CURRENT_URL=$(grep "^REACT_APP_BACKEND_URL=" "$FRONTEND_ENV" | cut -d'=' -f2)

echo "📋 Check 1: Frontend .env file"
echo "   Current URL: $CURRENT_URL"
echo "   Correct URL: $CORRECT_BACKEND_URL"

if [ "$CURRENT_URL" != "$CORRECT_BACKEND_URL" ]; then
    echo "   ⚠️  WRONG URL in .env! Fixing..."
    cp "$FRONTEND_ENV" "$FRONTEND_ENV.backup.$(date +%Y%m%d_%H%M%S)"
    sed -i "s|^REACT_APP_BACKEND_URL=.*|REACT_APP_BACKEND_URL=$CORRECT_BACKEND_URL|" "$FRONTEND_ENV"
    echo "   ✅ Fixed!"
    NEEDS_FIX=1
else
    echo "   ✅ Correct!"
fi

# Check 2: Supervisor configuration
echo ""
echo "📋 Check 2: Supervisor environment variables"

if grep -q "REACT_APP_BACKEND_URL=\"$CORRECT_BACKEND_URL\"" "$SUPERVISOR_CONF"; then
    echo "   ✅ Supervisor config correct!"
else
    echo "   ⚠️  Supervisor config needs updating!"
    echo "   This requires manual fix - supervisor config is protected"
    NEEDS_FIX=1
fi

# Check 3: Running process environment
echo ""
echo "📋 Check 3: Running frontend process"

YARN_PID=$(pgrep -f "yarn start" | head -1)
if [ ! -z "$YARN_PID" ]; then
    RUNNING_URL=$(sudo cat /proc/$YARN_PID/environ 2>/dev/null | tr '\0' '\n' | grep "^REACT_APP_BACKEND_URL=" | cut -d'=' -f2)
    echo "   Running with: $RUNNING_URL"
    
    if [ "$RUNNING_URL" = "$CORRECT_BACKEND_URL" ]; then
        echo "   ✅ Process has correct URL!"
    else
        echo "   ⚠️  Process has wrong URL! Restart needed."
        NEEDS_FIX=1
    fi
else
    echo "   ⚠️  Frontend not running!"
    NEEDS_FIX=1
fi

# Apply fixes if needed
if [ $NEEDS_FIX -eq 1 ]; then
    echo ""
    echo "🔄 Restarting frontend to apply fixes..."
    sudo supervisorctl restart frontend
    sleep 5
    echo "✅ Frontend restarted!"
    exit 0
else
    echo ""
    echo "✅ All checks passed! Configuration is perfect!"
    exit 0
fi
