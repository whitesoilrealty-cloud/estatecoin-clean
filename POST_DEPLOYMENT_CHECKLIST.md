# Post-Deployment Checklist

## Automated Database Configuration Check

After any deployment or update, run this verification script to ensure the database configuration is intact:

```bash
cd /app/backend
python3 verify_database_config.py
```

### Expected Output:
```
======================================================================
DATABASE CONFIGURATION VERIFICATION
======================================================================

✅ Environment Variables Verification:
   MONGO_URL: Points to MongoDB Atlas (cluster0.enz1gpp.mongodb.net)
   DB_NAME: estatecoin

✅ MongoDB Atlas Connection Successful!
📊 MongoDB Version: 8.0.15
📁 Database: estatecoin
📚 Collections Count: 25

✅ All critical collections present

📊 Data Verification:
   Users: 45
   Properties: 4

======================================================================
✅ DATABASE CONFIGURATION VERIFIED SUCCESSFULLY
======================================================================
```

### If Verification Fails:

1. **Check Environment Variables:**
   ```bash
   cat /app/backend/.env | grep -E "MONGO_URL|DB_NAME"
   ```
   
   Expected:
   ```
   MONGO_URL="mongodb+srv://...@cluster0.enz1gpp.mongodb.net/estatecoin..."
   DB_NAME="estatecoin"
   ```

2. **Check Backend Logs:**
   ```bash
   tail -n 50 /var/log/supervisor/backend.out.log | grep MongoDB
   ```

3. **Verify Services Running:**
   ```bash
   sudo supervisorctl status
   ```
   
   Expected:
   ```
   backend    RUNNING
   frontend   RUNNING
   ```
   
   Note: MongoDB should NOT be in the list (local MongoDB is disabled)

## Manual Verification Steps

### 1. Check MongoDB Atlas Connection
```bash
tail -n 50 /var/log/supervisor/backend.out.log
```

Look for:
```
✅ MongoDB Atlas Connected Successfully!
📊 MongoDB Version: 8.0.15
📁 Using Database: estatecoin
📚 Available Collections (25): ...
```

### 2. Test API Health
```bash
curl http://localhost:8001/api/health
```

Expected response:
```json
{
    "status": "healthy",
    "service": "EstateCoin Backend",
    "database": "connected"
}
```

### 3. Verify Frontend-Backend URL Match
```bash
# Check frontend URL
grep REACT_APP_BACKEND_URL /app/frontend/.env

# Check backend URL
grep APP_URL /etc/supervisor/conf.d/supervisord.conf
```

Both should point to the same domain.

### 4. Verify Local MongoDB is Disabled
```bash
ps aux | grep mongod | grep -v grep
```

Expected: No output (no process found)

## Critical Configuration Files

### DO NOT MODIFY:
- `/app/backend/.env` - Contains MONGO_URL and DB_NAME
- `/app/frontend/.env` - Contains REACT_APP_BACKEND_URL
- `/etc/supervisor/conf.d/supervisord.conf` - Service configurations

### Safe to Modify:
- Application code in `/app/backend/` and `/app/frontend/src/`
- Static assets and styles
- Frontend components and pages

## Common Issues and Solutions

### Issue 1: "Database connection failed"
**Solution:**
1. Verify MONGO_URL in `/app/backend/.env` hasn't changed
2. Check backend logs for specific error
3. Restart backend: `sudo supervisorctl restart backend`

### Issue 2: "Preview Unavailable"
**Solution:**
- This is an Emergent platform infrastructure message
- Verify services are running: `sudo supervisorctl status`
- Check if backend API responds: `curl http://localhost:8001/api/health`
- If backend is healthy, the issue is with preview infrastructure, not the app

### Issue 3: "No data showing in app"
**Solution:**
1. Run verification script: `python3 /app/backend/verify_database_config.py`
2. Check if correct database: Should be "estatecoin" with 25 collections
3. Verify user count: Should show 45 users, 4 properties

### Issue 4: "Local MongoDB started automatically"
**Solution:**
```bash
sudo supervisorctl stop mongodb
sudo supervisorctl remove mongodb
```

## Deployment Success Criteria

✅ All items must be TRUE:

- [ ] Backend service running
- [ ] Frontend service running  
- [ ] MongoDB Atlas connected (version 8.0.15)
- [ ] Database name is "estatecoin"
- [ ] 25 collections present
- [ ] Users count: 45
- [ ] Properties count: 4
- [ ] API health check returns 200 OK
- [ ] Local MongoDB NOT running
- [ ] Frontend/Backend URLs match
- [ ] No critical errors in logs

## Quick Command Summary

```bash
# Verify database configuration
cd /app/backend && python3 verify_database_config.py

# Check services status
sudo supervisorctl status

# Check backend logs
tail -n 50 /var/log/supervisor/backend.out.log

# Test API
curl http://localhost:8001/api/health

# Restart services if needed
sudo supervisorctl restart backend
sudo supervisorctl restart frontend
```

## Contact & Documentation

For more information, see:
- `DEPLOYMENT_DATABASE_CONFIG.md` - Detailed database configuration
- `MONGODB_ATLAS_ONLY_CONFIGURATION.md` - MongoDB Atlas setup
- `URL_MISMATCH_FIX.md` - URL configuration details

## Last Updated
November 10, 2024
