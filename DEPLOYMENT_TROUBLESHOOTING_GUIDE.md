# 🔧 Deployment Troubleshooting Flowchart

## 🎯 Start Here: What's the problem?

---

## Problem 1: "Properties not loading" / "CORS errors"

### Step 1: Check Console
Open browser console (F12) and look for the API Configuration line.

**What do you see?**

#### Option A: `API Configuration: {BACKEND_URL: https://estatecoin.in, ...}`
✅ **Environment variable is correct!**

→ **Go to Problem 2** (Backend CORS issue)

#### Option B: `API Configuration: {BACKEND_URL: https://tokenpush.emergent.host, ...}`
❌ **Environment variable is WRONG!**

→ **Follow these steps:**

1. **Check Emergent Dashboard Environment Variables**
   ```
   Go to: Emergent Dashboard → Project Settings → Environment Variables
   
   Verify:
   REACT_APP_BACKEND_URL=https://estatecoin.in
   
   If missing or wrong:
   - Add/Update it
   - Click "Save"
   - Trigger NEW deployment (full rebuild required)
   ```

2. **Verify Local .env (for reference)**
   ```bash
   cat /app/frontend/.env | grep REACT_APP_BACKEND_URL
   # Should show: REACT_APP_BACKEND_URL=https://estatecoin.in
   ```

3. **After Redeployment**
   - Open https://estatecoin.in in INCOGNITO mode
   - Check console again
   - API Configuration should now show correct URL

---

## Problem 2: CORS errors with correct URL

### Symptoms:
```
✅ API Configuration: {BACKEND_URL: https://estatecoin.in, ...}
❌ Access to fetch at 'https://estatecoin.in/api/properties' has been blocked by CORS
```

### Solution Steps:

#### Step 1: Check Backend Environment Variable
```bash
cat /app/backend/.env | grep FRONTEND_URL
# Should show: FRONTEND_URL="https://estatecoin.in"
```

If wrong, fix it:
```bash
# Edit /app/backend/.env
# Set: FRONTEND_URL="https://estatecoin.in"
# Then redeploy or restart backend
```

#### Step 2: Verify Backend CORS Configuration
Check `/app/backend/server.py` has:

```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://estatecoin.in"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

#### Step 3: Test Backend Directly
```bash
curl -I https://estatecoin.in/api/properties

# Should return:
# HTTP/2 200
# access-control-allow-origin: https://estatecoin.in
```

If no access-control headers:
- Backend is not serving CORS headers
- Check if backend is running
- Verify backend .env and server.py configuration
- Redeploy backend

---

## Problem 3: Old version showing after deployment

### Symptoms:
```
Deployed version 1.7.0
But console shows: 📱 EstateCoin App Version: 1.6.0
```

### Cause: Browser/Service Worker Cache

### Solution:

#### Step 1: Hard Refresh
- Windows/Linux: `Ctrl + Shift + R`
- Mac: `Cmd + Shift + R`

Still old version? → Step 2

#### Step 2: Clear Service Worker
1. Open DevTools (F12)
2. Go to "Application" tab
3. Click "Service Workers" in left sidebar
4. Find "firebase-messaging-sw.js"
5. Click "Unregister"
6. Close browser completely
7. Reopen in incognito mode
8. Test again

Still old version? → Step 3

#### Step 3: Clear Browser Cache
Chrome:
1. Settings → Privacy and security
2. Clear browsing data
3. Select "Cached images and files"
4. Time range: "All time"
5. Click "Clear data"

Still old version? → Step 4

#### Step 4: Deployment Issue
The new version didn't actually deploy.

Check:
1. Emergent Dashboard → Deployments → Check latest deployment status
2. Was it successful?
3. Check build logs for errors
4. If failed, fix errors and redeploy
5. If successful but still showing old version:
   - Environment variables might not have been applied
   - Follow Problem 1 solution

---

## Problem 4: Deployment fails / Build errors

### Check Build Logs

Go to Emergent Dashboard → Deployments → View logs

#### Common Error 1: "Module not found"
**Cause:** Missing dependencies

**Solution:**
```bash
cd /app/frontend
yarn install
# or
cd /app/backend
pip install -r requirements.txt

# Commit changes and redeploy
```

#### Common Error 2: "Environment variable undefined"
**Cause:** Required env var missing in deployment platform

**Solution:**
1. Go to Emergent Dashboard → Environment Variables
2. Add all required variables (see DEPLOYMENT_CHECKLIST.md)
3. Save
4. Redeploy

#### Common Error 3: "Build failed: TypeScript/ESLint errors"
**Cause:** Code has linting errors

**Solution:**
```bash
cd /app/frontend
yarn lint --fix
# or
yarn build

# Fix any errors shown
# Commit fixes
# Redeploy
```

#### Common Error 4: "Out of memory"
**Cause:** Build process needs more memory

**Solution:**
- Contact Emergent support
- May need to upgrade build environment
- Or optimize build process (reduce bundle size)

---

## Problem 5: Some pages work, others don't

### Symptoms:
- Homepage loads fine
- Properties page shows errors
- Or vice versa

### Diagnosis Steps:

#### Step 1: Check Console on Failing Page
What errors do you see?

**Error: "Failed to fetch /api/properties"**
→ Backend API issue, see Problem 2

**Error: "Cannot read property of undefined"**
→ Frontend code error, check browser console for stack trace

**Error: "404 Not Found"**
→ API endpoint doesn't exist or route is wrong

#### Step 2: Test API Endpoint Directly
```bash
# Test the failing endpoint
curl https://estatecoin.in/api/properties
curl https://estatecoin.in/api/auth/me

# Should return JSON, not error
```

If returns error:
- Backend endpoint may not exist
- Backend may not be running
- Check backend logs: `tail -n 100 /var/log/supervisor/backend.err.log`

#### Step 3: Check Network Tab
1. Open DevTools (F12)
2. Go to "Network" tab
3. Refresh page
4. Look for failed requests (red)
5. Click on failed request
6. Check "Response" tab for error details

---

## Problem 6: WebSocket connection errors

### Symptoms:
```
WebSocket connection to 'wss://estatecoin.in/...' failed
```

### Solution:

#### For Trading Page WebSocket:
1. Ensure backend WebSocket endpoint is configured
2. Check if wss:// (secure WebSocket) is used
3. Verify Emergent platform supports WebSocket connections
4. Check backend logs for WebSocket errors

#### Quick Test:
```javascript
// In browser console:
const ws = new WebSocket('wss://estatecoin.in/ws/trading');
ws.onopen = () => console.log('✅ WebSocket connected');
ws.onerror = (e) => console.log('❌ WebSocket error', e);
```

If fails:
- Backend WebSocket not configured
- Or platform doesn't support WebSocket
- Contact Emergent support

---

## Problem 7: Authentication not working after deployment

### Symptoms:
- Can't login
- Token errors
- "Unauthorized" errors

### Diagnosis:

#### Step 1: Check JWT Secret
Backend .env should have:
```
JWT_SECRET=your-secret-key
```

If missing or changed after deployment:
- All existing tokens become invalid
- Users need to re-login
- This is NORMAL after JWT_SECRET change

#### Step 2: Test Auth Endpoint
```bash
# Test login endpoint
curl -X POST https://estatecoin.in/api/auth/request-otp \
  -H "Content-Type: application/json" \
  -d '{"phoneNumber":"+1234567890"}'

# Should return success response
```

#### Step 3: Check Firebase Configuration
If using Firebase Auth:
- Verify all Firebase env vars are set in deployment
- Check Firebase console for any API key restrictions
- Ensure domain is whitelisted in Firebase

---

## 🎯 Decision Tree Summary

```
Problem?
│
├─ Properties not loading
│  └─ Check API Configuration URL
│     ├─ Wrong URL → Fix environment variables → Redeploy
│     └─ Correct URL → Check CORS → Fix backend
│
├─ Old version showing
│  └─ Clear cache/service worker
│     └─ Still old? → Check deployment status
│
├─ Build fails
│  └─ Check build logs
│     ├─ Missing deps → Install & redeploy
│     ├─ Lint errors → Fix & redeploy
│     └─ Env vars → Add to dashboard
│
├─ Some pages fail
│  └─ Test API endpoints directly
│     └─ Check backend logs
│
└─ Auth issues
   └─ Verify JWT & Firebase config
```

---

## 🆘 When to Ask for Help

Contact support if:

1. ✅ You've followed all steps in this guide
2. ✅ You've checked environment variables multiple times
3. ✅ You've cleared cache and tested in incognito
4. ✅ Build succeeds but site still broken
5. ✅ Deployment logs show errors you don't understand

**Before asking:**
- [ ] Provide deployment logs
- [ ] Provide browser console errors (screenshot)
- [ ] Share what steps you've already tried
- [ ] Mention which section of this guide you followed

---

## 📝 Document Your Issues

When you encounter and solve a new issue:

1. **Add it to this guide**
2. **Include symptoms, cause, and solution**
3. **Help future you (and others)!**

Template:
```
## Problem X: [Brief description]

### Symptoms:
- [What you see]

### Cause:
- [Why it happens]

### Solution:
- [Step-by-step fix]
```

---

**Last Updated:** [Current Date]
**Covers:** Deployment issues up to version 1.6.0

---

*Keep calm and debug systematically! 🧘‍♂️*
