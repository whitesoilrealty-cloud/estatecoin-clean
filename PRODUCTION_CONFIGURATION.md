# 🌐 ESTATECOIN PRODUCTION CONFIGURATION

**Last Updated:** 2024-11-12  
**Status:** ✅ CONFIGURED

---

## 📋 OVERVIEW

This document defines the standard production configuration for EstateCoin platform across all deployments. These settings ensure consistent behavior on both production (estatecoin.in) and preview (atlas-connect-4.preview.emergentagent.com) domains.

---

## 🔧 ENVIRONMENT VARIABLES

### **Backend Configuration** (`/app/backend/.env`)

```bash
# ==================== DATABASE ====================
MONGO_URL="mongodb+srv://whitesoilrealty_db_user:8ZFFQJjLXWJYNs39@cluster0.enz1gpp.mongodb.net/estatecoin?retryWrites=true&w=majority&appName=Cluster0"
DB_NAME="estatecoin"

# ==================== API URLs ====================
BACKEND_URL="https://estatecoin.in/api"
API_BASE_URL="https://estatecoin.in/api"
NEXT_PUBLIC_API_URL="https://estatecoin.in/api"
FRONTEND_URL="https://estatecoin.in"

# Preview domain for testing
PREVIEW_URL="https://secure-logout-fix.preview.emergentagent.com"

# ==================== CORS CONFIGURATION ====================
CORS_ORIGIN="https://estatecoin.in"
CORS_ORIGINS="https://estatecoin.in,https://secure-logout-fix.preview.emergentagent.com"

# ==================== COOKIE CONFIGURATION ====================
COOKIE_DOMAIN=".estatecoin.in"
SESSION_COOKIE_SECURE="true"
SESSION_COOKIE_SAMESITE="None"

# ==================== AUTHENTICATION ====================
JWT_SECRET_KEY="your-secret-key-change-in-production-09876543210"
ACCESS_TOKEN_EXPIRE_MINUTES="43200"  # 30 days

# ==================== THIRD-PARTY SERVICES ====================
PAYMENT_GATEWAY_URL="https://payment.estatecoin.com"
QR_CODE_SERVICE_URL="https://api.qrserver.com/v1/create-qr-code/"
PAYMENT_SECRET_KEY="your_payment_secret_key_here"
ENVIRONMENT="development"
RESEND_API_KEY="re_8HJcj98v_hESYZCxuTM6V5boASqXHTxvF"

# ==================== FIREBASE ADMIN SDK ====================
FIREBASE_PROJECT_ID="estate-coin"
FIREBASE_PRIVATE_KEY_ID="d8a50fa0a1c47af6be3a12f8d78ebea938442177"
FIREBASE_CLIENT_EMAIL="firebase-adminsdk-fbsvc@estate-coin.iam.gserviceaccount.com"
FIREBASE_CLIENT_ID="114012593271285805500"

# ==================== MANUAL PAYMENTS & EMAIL ====================
MANUAL_PAYMENT_SMTP_USER="whitesoilrealty@gmail.com"
MANUAL_PAYMENT_SMTP_PASS="asra wths bjrw xmoz"
MANUAL_PAYMENT_ADMIN_EMAIL="whitesoilrealty@gmail.com"
MANUAL_PAYMENT_SENDER_NAME="EstateCoin Notifications"
MANUAL_PAYMENT_ADMIN_PASSWORD="SecureAdminPass2024!"
```

---

### **Frontend Configuration** (`/app/frontend/.env`)

```bash
# ==================== API CONFIGURATION ====================
FRONTEND_URL=https://estatecoin.in
BACKEND_URL=https://estatecoin.in/api
API_BASE_URL=https://estatecoin.in/api
NEXT_PUBLIC_API_URL=https://estatecoin.in/api
REACT_APP_BACKEND_URL=https://estatecoin.in/api

# Preview domain for testing
PREVIEW_URL=https://secure-logout-fix.preview.emergentagent.com

# ==================== WEBPACK DEV SERVER ====================
WDS_SOCKET_PORT=443

# ==================== FIREBASE CLIENT CONFIGURATION ====================
REACT_APP_FIREBASE_API_KEY=AIzaSyC_XZV2iHDnZCgdAKb0AE3CJvpD2LgUO8E
REACT_APP_FIREBASE_AUTH_DOMAIN=estate-coin.firebaseapp.com
REACT_APP_FIREBASE_PROJECT_ID=estate-coin
REACT_APP_FIREBASE_STORAGE_BUCKET=estate-coin.firebasestorage.app
REACT_APP_FIREBASE_MESSAGING_SENDER_ID=349281595013
REACT_APP_FIREBASE_APP_ID=1:349281595013:web:78c13f2f158287990703ec
REACT_APP_FIREBASE_MEASUREMENT_ID=G-4EELR72K47
```

---

## 🔐 CORS CONFIGURATION

### **Backend CORS Settings** (`/app/backend/server.py`)

```python
# CORS Configuration - Production and Preview Origins
ALLOWED_ORIGINS = [
    "https://estatecoin.in",
    "https://www.estatecoin.in",
    "https://secure-logout-fix.preview.emergentagent.com",
    "http://localhost:3000",  # Local development
]

# CORS Middleware Settings
allow_credentials = True
allow_methods = ["*"]
allow_headers = ["*"]
```

**Key Features:**
- ✅ Credentials enabled for cookie-based authentication
- ✅ All HTTP methods supported (GET, POST, PUT, DELETE, OPTIONS, PATCH)
- ✅ All headers allowed for flexibility
- ✅ Production and preview domains explicitly listed
- ✅ Localhost included for local development

---

## 🍪 COOKIE CONFIGURATION

### **Settings**
- **Domain:** `.estatecoin.in` (works across all subdomains)
- **Secure:** `true` (HTTPS only)
- **SameSite:** `None` (cross-origin support)
- **HttpOnly:** `true` (prevent JavaScript access)
- **Max Age:** 7 days (604800 seconds)

### **Purpose**
These settings enable secure, cross-origin authentication using httponly cookies instead of localStorage tokens.

---

## 🌍 DOMAIN ROUTING

### **Production Domain**
- **Primary:** `https://estatecoin.in`
- **Alternative:** `https://www.estatecoin.in`
- **API Endpoint:** `https://estatecoin.in/api`

### **Preview Domain**
- **URL:** `https://secure-logout-fix.preview.emergentagent.com`
- **API Endpoint:** `https://secure-logout-fix.preview.emergentagent.com/api`
- **Purpose:** Testing and staging before production deployment

### **Frontend URL Detection**
The frontend automatically detects the domain it's accessed from:
1. **Priority 1:** Use `REACT_APP_BACKEND_URL` environment variable if set
2. **Priority 2:** Use `window.location.origin + '/api'` for dynamic detection
3. **Fallback:** Use `https://estatecoin.in/api` as default

This ensures the application works on both production and preview domains without code changes.

---

## 🚀 DEPLOYMENT CHECKLIST

### **Before Every Deployment**

- [ ] Verify all environment variables are set correctly
- [ ] Ensure CORS origins include the target domain
- [ ] Confirm cookie domain matches the deployment domain
- [ ] Check JWT_SECRET_KEY is properly configured
- [ ] Verify MongoDB connection string is correct
- [ ] Test Firebase configuration
- [ ] Validate all API URLs point to correct domains

### **After Deployment**

- [ ] Test login functionality
- [ ] Verify cookies are being set correctly (check DevTools)
- [ ] Test logout functionality
- [ ] Confirm session persistence across page refreshes
- [ ] Test CORS by accessing from different origins
- [ ] Verify API endpoints are accessible
- [ ] Check backend logs for errors

---

## 🔧 UPDATING CONFIGURATION

### **To Add a New Domain**

1. **Update Backend .env:**
   ```bash
   CORS_ORIGINS="https://estatecoin.in,https://new-domain.com,..."
   ```

2. **Update server.py:**
   ```python
   ALLOWED_ORIGINS = [
       "https://estatecoin.in",
       "https://new-domain.com",  # Add new domain here
       ...
   ]
   ```

3. **Restart Backend:**
   ```bash
   sudo supervisorctl restart backend
   ```

### **To Change Primary Domain**

1. Update all `estatecoin.in` references to new domain
2. Update `COOKIE_DOMAIN` to new domain pattern (e.g., `.newdomain.com`)
3. Update `FRONTEND_URL` and all API URLs
4. Restart both backend and frontend services

---

## 📊 MONITORING

### **Health Checks**
- Backend: `https://estatecoin.in/api/health`
- Frontend: `https://estatecoin.in`

### **Key Logs to Monitor**
- `/var/log/supervisor/backend.out.log` - Backend requests and responses
- `/var/log/supervisor/backend.err.log` - Backend errors and debug info
- `/var/log/supervisor/frontend.out.log` - Frontend build and startup
- `/app/logs/auth_debug.log` - Authentication flow details

### **Common Issues**

| Issue | Symptom | Solution |
|-------|---------|----------|
| CORS Error | 401/403 on API calls | Add origin to ALLOWED_ORIGINS |
| Cookie Not Set | Login succeeds but session not persisted | Check cookie domain matches |
| 404 on API | API calls return 404 | Verify /api prefix in URL |
| Token Invalid | 401 after login | Check JWT_SECRET_KEY consistency |

---

## 🔄 ROLLBACK PROCEDURE

If deployment fails:

1. **Identify the issue** in logs
2. **Rollback environment variables** to previous working state
3. **Restart services:**
   ```bash
   sudo supervisorctl restart all
   ```
4. **Verify functionality** on production domain
5. **Document the issue** for future reference

---

## 📝 NOTES

- **Security:** Never commit `.env` files with production secrets to public repositories
- **Consistency:** Always use these configurations for new deployments
- **Testing:** Test on preview domain before deploying to production
- **Documentation:** Update this file whenever configuration changes
- **Backup:** Keep a secure backup of all environment variables

---

## ✅ CONFIGURATION VERIFICATION

Run these commands to verify configuration:

```bash
# Backend environment
grep -E "CORS_ORIGIN|FRONTEND_URL|BACKEND_URL" /app/backend/.env

# Frontend environment
grep -E "REACT_APP_BACKEND_URL|FRONTEND_URL" /app/frontend/.env

# CORS origins in code
grep -A 5 "ALLOWED_ORIGINS" /app/backend/server.py

# Check services status
sudo supervisorctl status
```

---

**Last Configuration Update:** 2024-11-12  
**Configuration Valid For:** estatecoin.in + atlas-connect-4.preview.emergentagent.com  
**Next Review Date:** As needed for new deployments
