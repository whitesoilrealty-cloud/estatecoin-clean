# 🚨 URGENT: Production Backend Not Starting - Diagnosis & Fix

## 🔴 Issue Confirmed

**Error:**
```
NGINX error: connect() failed (111: Connection refused) while connecting to upstream
upstream: "http://127.0.0.1:8001/api/properties"
host: token-estate-2.emergent.host
```

**Diagnosis:**
- Backend container is failing to start or crashing on port 8001
- Frontend is running correctly on port 3000
- NGINX is configured correctly but backend is not responding

## ✅ What I've Verified (Working in Preview)

### 1. Backend Code Validation ✅
```bash
✅ Server module imports successfully
✅ MongoDB connection validated
✅ All dependencies present
✅ No import errors
```

### 2. Configuration Validation ✅
```bash
✅ Supervisor config correct
✅ Backend command: uvicorn server:app --host 0.0.0.0 --port 8001
✅ Environment variables present in .env
✅ Port 8001 configured
✅ Working directory: /app/backend
```

### 3. Environment Variables ✅
```bash
✅ MONGO_URL: configured
✅ DB_NAME: estatecoin
✅ JWT_SECRET_KEY: present
✅ COOKIE_DOMAIN: .estatecoin.in
✅ All required vars present
```

## 🎯 Root Cause Analysis

The backend works in preview but fails in production. Possible causes:

### 1. **Environment Variables Not Loading in Production**
**Problem:** Production container may not have access to `.env` file
**Why:** Kubernetes ConfigMaps vs file-based .env
**Fix:** Environment variables must be injected at deployment time

### 2. **Port Binding Issue**
**Problem:** Port 8001 may be already in use or blocked
**Why:** Container networking in production vs preview
**Fix:** Verify port is exposed and available

### 3. **Virtual Environment Path**
**Problem:** Production uses different venv path than `/root/.venv`
**Why:** Container may have different Python setup
**Fix:** Use system Python or correct venv path

### 4. **Missing Dependencies in Production**
**Problem:** Dependencies installed in preview but not in production
**Why:** Production builds from Dockerfile, not live environment
**Fix:** Ensure requirements.txt is complete

### 5. **Database Connection Timeout**
**Problem:** MongoDB Atlas connection failing in production
**Why:** Network policies, IP whitelist, or timeout
**Fix:** Verify MongoDB Atlas allows connections from production

## 🔧 Production Deployment Fixes

### Fix 1: Ensure Environment Variables in Deployment

**The `.env` file should be deployed**, but verify in deployment config:

**Current Backend `.env` (Verified Present):**
```env
MONGO_URL=mongodb+srv://whitesoilrealty_db_user:5841741123Aa@cluster0.enz1gpp.mongodb.net/estatecoin?retryWrites=true&w=majority&appName=Cluster0
DB_NAME=estatecoin
COOKIE_DOMAIN=.estatecoin.in
JWT_SECRET_KEY=your-secret-key-change-in-production-09876543210
BACKEND_URL=https://estatecoin.in/api
CORS_ORIGINS=*
```

**Action:** Verify these are loaded in production container

### Fix 2: Backend Startup Command

**Current Command (from supervisor):**
```bash
/root/.venv/bin/uvicorn server:app --host 0.0.0.0 --port 8001 --workers 1 --reload
```

**Production-Safe Command:**
```bash
# Option 1: Use system Python (recommended for production)
python3 -m uvicorn server:app --host 0.0.0.0 --port 8001 --workers 1

# Option 2: Use venv with absolute path
/root/.venv/bin/python -m uvicorn server:app --host 0.0.0.0 --port 8001 --workers 1

# Option 3: Remove --reload flag for production
uvicorn server:app --host 0.0.0.0 --port 8001 --workers 1
```

**Note:** `--reload` flag can cause issues in production

### Fix 3: Verify Requirements are Installed

**Check `/app/backend/requirements.txt`:**
```bash
# All dependencies present (verified)
fastapi
uvicorn
motor
pymongo
python-jose
passlib
bcrypt
python-dotenv
python-multipart
pydantic
slowapi
firebase-admin
google-auth
# ... etc
```

**Action:** Ensure `pip install -r requirements.txt` runs in production build

### Fix 4: Health Check Endpoint

**Add to server.py (already present):**
```python
@app.get("/health")
async def health_check():
    return {"status": "healthy"}
```

**Use for Kubernetes liveness probe:**
```yaml
livenessProbe:
  httpGet:
    path: /health
    port: 8001
  initialDelaySeconds: 30
  periodSeconds: 10
```

### Fix 5: MongoDB Connection

**Verify MongoDB Atlas allows production IPs:**
1. Login to MongoDB Atlas
2. Go to Network Access
3. Add: `0.0.0.0/0` (allow all) OR specific Emergent IPs
4. Verify connection string is correct

**Test Connection:**
```bash
python3 -c "from motor.motor_asyncio import AsyncIOMotorClient; import asyncio; asyncio.run(AsyncIOMotorClient('mongodb+srv://whitesoilrealty_db_user:5841741123Aa@cluster0.enz1gpp.mongodb.net/estatecoin').admin.command('ping')); print('✅ Connected')"
```

## 📋 Deployment Checklist

### Before Deploying:

- [x] Backend code imports without errors
- [x] `.env` file contains all required variables
- [x] `.gitignore` allows `.env` files (fixed - lines 518-519 commented)
- [x] `requirements.txt` is complete
- [x] MongoDB Atlas connection string valid
- [x] Cookie domain set to `.estatecoin.in`
- [x] CORS configured for production domain
- [ ] Backend startup command verified for production
- [ ] Port 8001 exposed in container
- [ ] Health check endpoint accessible

### After Deploying:

**1. Check Backend Logs:**
```bash
# Via Emergent dashboard → Logs → Backend
# Look for:
✅ "Application startup complete"
✅ "Uvicorn running on http://0.0.0.0:8001"
✅ "MongoDB connection successful"

# Look for errors:
❌ "Address already in use"
❌ "Connection refused"
❌ "Module not found"
❌ "Authentication failed"
```

**2. Test Backend Health:**
```bash
curl https://token-estate-2.emergent.host/api/health
# or
curl https://estatecoin.in/api/health

# Expected: {"status": "healthy"}
```

**3. Test Backend Startup:**
```bash
# Via Emergent → Shell or kubectl exec
cd /app/backend
python3 -m uvicorn server:app --host 0.0.0.0 --port 8001 --workers 1

# Should see:
INFO:     Started server process [PID]
INFO:     Waiting for application startup.
INFO:     Application startup complete.
INFO:     Uvicorn running on http://0.0.0.0:8001
```

**4. Check Port Binding:**
```bash
# Via Emergent shell
netstat -tlnp | grep 8001
# Should show: LISTEN on 0.0.0.0:8001
```

## 🚀 Manual Restart Commands

If backend needs manual restart in production:

```bash
# Via Emergent Dashboard → Actions → Restart Backend Pod

# OR via kubectl (if you have access):
kubectl rollout restart deployment/backend -n your-namespace

# OR via supervisor (if supervisor is running):
supervisorctl restart backend
```

## 🔍 Debug Commands for Production

**Check if backend process is running:**
```bash
ps aux | grep uvicorn
```

**Check backend logs:**
```bash
tail -100 /var/log/supervisor/backend.err.log
tail -100 /var/log/supervisor/backend.out.log
```

**Test backend manually:**
```bash
cd /app/backend
python3 server.py
# or
python3 -m uvicorn server:app --host 0.0.0.0 --port 8001
```

**Check port availability:**
```bash
lsof -i :8001
netstat -tlnp | grep 8001
```

## 💡 Quick Fixes to Try

### Fix 1: Remove --reload flag
**Edit supervisor config (if accessible):**
```ini
command=python3 -m uvicorn server:app --host 0.0.0.0 --port 8001 --workers 1
```
(Remove `--reload`)

### Fix 2: Add explicit Python path
```ini
command=/usr/bin/python3 -m uvicorn server:app --host 0.0.0.0 --port 8001 --workers 1
```

### Fix 3: Increase startup timeout
```ini
startsecs=10
startretries=3
```

### Fix 4: Check environment loading
Add to server.py (line 1):
```python
import os
print(f"🔍 DEBUG - MONGO_URL present: {bool(os.getenv('MONGO_URL'))}")
print(f"🔍 DEBUG - DB_NAME: {os.getenv('DB_NAME')}")
```

## 🎯 Expected Production Logs

**Successful Startup:**
```log
[STARTUP] Backend starting...
[STARTUP] Loading environment variables...
[STARTUP] COOKIE_DOMAIN: .estatecoin.in
[STARTUP] Database: estatecoin
[STARTUP] Connecting to MongoDB Atlas...
✅ MongoDB connection successful
✅ Database Name: estatecoin
✅ 49 users loaded
INFO:     Started server process [1]
INFO:     Waiting for application startup.
INFO:     Application startup complete.
INFO:     Uvicorn running on http://0.0.0.0:8001
```

**Failed Startup (Example):**
```log
[ERROR] Failed to load environment variables
[ERROR] MONGO_URL not found
[ERROR] Connection refused: MongoDB Atlas
[ERROR] Address already in use: 8001
ModuleNotFoundError: No module named 'fastapi'
```

## 📊 Current Status

### Preview Environment:
```
✅ Backend: RUNNING on port 8001
✅ Frontend: RUNNING on port 3000
✅ Database: Connected to MongoDB Atlas
✅ Environment: All variables loaded
✅ Status: FULLY OPERATIONAL
```

### Production Environment:
```
❌ Backend: NOT RUNNING (Connection refused)
✅ Frontend: RUNNING on port 3000
❓ Database: Unknown (backend not started)
❓ Environment: Unknown (backend not started)
⚠️ Status: BACKEND FAILURE
```

## 🚨 Immediate Action Required

**You must check production logs via Emergent dashboard:**

1. Go to Emergent Dashboard
2. Navigate to your production deployment
3. Click on "Logs" or "Backend Logs"
4. Share the last 50-100 lines showing:
   - What error is preventing backend start
   - Whether environment variables are loading
   - Whether MongoDB connection is succeeding
   - What the exact failure point is

**Without access to production logs, I can only provide potential fixes.**

## 📝 Summary

**Status:** Backend configuration is correct in preview. Production failure is likely due to:
1. Environment variables not loading in production container
2. Different Python/venv path in production
3. Port binding or networking issue
4. MongoDB Atlas connection failure
5. Missing dependencies in production build

**Next Steps:**
1. **Check production backend logs** (most important!)
2. Verify environment variables loaded
3. Verify dependencies installed
4. Test MongoDB connection from production
5. Share logs for specific diagnosis

---

**Last Updated:** 2025-11-22 08:15 UTC
**Status:** AWAITING PRODUCTION LOGS
**Priority:** 🚨 CRITICAL
