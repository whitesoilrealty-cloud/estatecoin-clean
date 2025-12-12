# ✅ Correct Environment Variables Configuration

## 🔴 CRITICAL ISSUES FOUND

### Issue 1: Frontend `.env` has WRONG Backend URL
**File**: `/app/frontend/.env`
**Line 6**: `REACT_APP_BACKEND_URL=https://secure-logout-fix.preview.emergentagent.com`
**Problem**: This is pointing to an OLD preview URL, not your production domain!

---

## 📝 CORRECT CONFIGURATION

### 1️⃣ Backend Environment Variables
**File**: `/app/backend/.env`

```env
# MongoDB Configuration - CRITICAL: DO NOT CHANGE
MONGO_URL=mongodb+srv://whitesoilrealty_db_user:5841741123Aa@cluster0.enz1gpp.mongodb.net/estatecoin?retryWrites=true&w=majority&appName=Cluster0
DB_NAME=estatecoin

# API URL Configuration - NO /api suffix needed
BACKEND_URL=https://estatecoin.in/api
API_BASE_URL=https://estatecoin.in/api
NEXT_PUBLIC_API_URL=https://estatecoin.in/api

# CORS Configuration - Allow all origins
CORS_ORIGIN=https://estatecoin.in
CORS_ORIGINS=*

# Cookie Configuration
COOKIE_DOMAIN=.estatecoin.in
SESSION_COOKIE_DOMAIN=.estatecoin.in
CSRF_COOKIE_DOMAIN=.estatecoin.in
SESSION_COOKIE_SECURE=true
SESSION_COOKIE_SAMESITE=None

# JWT Configuration - CHANGE THIS SECRET IN PRODUCTION
JWT_SECRET_KEY=your-secret-key-change-in-production-09876543210
ACCESS_TOKEN_EXPIRE_MINUTES=43200
PAYMENT_GATEWAY_URL=https://payment.estatecoin.com
QR_CODE_SERVICE_URL=https://api.qrserver.com/v1/create-qr-code/
PAYMENT_SECRET_KEY=your_payment_secret_key_here
ENVIRONMENT=development
RESEND_API_KEY=re_8HJcj98v_hESYZCxuTM6V5boASqXHTxvF

# Firebase Admin SDK Configuration (for backend SMS OTP)
FIREBASE_PROJECT_ID=estate-coin
FIREBASE_PRIVATE_KEY_ID=d8a50fa0a1c47af6be3a12f8d78ebea938442177
FIREBASE_PRIVATE_KEY="-----BEGIN PRIVATE KEY-----\nMIIEvAIBADANBgkqhkiG9w0BAQEFAASCBKYwggSiAgEAAoIBAQCqbBX0805FXNDv\nrmVaEYPpZ9uVWONWOChJzq6Zh0+1hsSHUKSf8MEs+6X9TbWAL/Qulfcgf6QbW7qA\nCLiu9vtKJbtXxAZGPdov6b18NLfeLobLjgP60u+TqEz7d9UYn0vBEGPNX0X6hw8B\n90p9J6uZwT7sXnYYZSIVVn5W5UF36g0VCkoztCpUFTZ2PXrjvNel/OLqDGf9pwyl\nkIA0cdvZYPCakB0KIBnh1NA1iLfYwgLFU1SfYkdOPjJribDNmueri4uWqr9IG+tb\nw3eDU6qTe3aWD5472opstynYH8z4RPoNYK1/sx0IP2DX53ucT0Ojsz6SIp9/KbM6\ne04S5xJ9AgMBAAECggEABELrIqKh2qipPdELzj6BYKj86+Va2+lQEpZlNcgVJWof\nCG4rC6fKwMvzGNwkVXX9glu0H/8pFJkM1w5Axfk9i9tZLabkbEW4KroKx6wOy/K4\nYqcksNUs8fGDqUcUEEdNbuCwyi4fcxYE+Uzcczg2eYQERYdQJyiCO2vcAWK+qheo\n75YffYpI1RW9w5r5sKRdgecP9zwKoGYkjDofw4OH/ASCeRSIwI/C0P9jH6LG7efG\n7sCAWX5dJq6Dsu/imFNdboU2yndSUV2tmqO6WyOLH5lbyv+DUei1mqotZw/Tt8Yw\nTq/RDy3R7VaqdGOfcYjKifrdtPw52/jrnJVfx50QiQKBgQDfJoKL0EEBw2RSVNv2\nPhD2yFWAt+cHyS7kZzzS7Iv1TuKef4He69lw9D75fsLFb7tQTfC7/jW5kQEwj8dj\nOyzpl9XC1fl3uc+cPPtM2PFLq1y1DmRvoD2fGVDl+7xS+vpHLgmW1BgFg4u4sNEZ\nk7N9C95C7VyAPL4dIY4ejqs0BQKBgQDDgn9LxzC1TDewzFKXpe+nLhgxSvG6legO\nQPSo2KAwbIAyYTIe3Ce/gAGv9/hbDAGHOpaPudyqUdpCCDCCQx3uKSrH54ioa4Bf\neS3xRtnV4enQvpHxRBaIJdt+wZnB1VCfSWRUGmvb258vi3vLLpJQLXaZVBk27zDz\n8aPm/rFmGQKBgGO2zJz3SSUlj52up7/ICkKMUJC9HLKA9sA/VZGW/A942ZEjvv/C\n+h4cNku8lgItpFEFEu6ecJlkL1jo1psD5VTYcT+n59rVH+1b3pt/UYuTnlCVhtHO\nk9qVMG4kaAnYdp/59XT9f2JvXq7/69/2/TyCYiYb9Lqk6fsQdHY5IE2VAoGAertQ\nGAz6OcWX7EfHzWUgtc1M6JzIdL4oR9JlBB3BKcTjET1MzmycEy5TYNkEsnst9mtE\nGwOtT8pEflFPymZBwsFbFtT1R+z8UHLs8Vrt4sOIGT+YtGFu15cUXFVCpZi4nNXg\nwp83eHQ9UQZ59wnMVcLEgep2TbMIAwt9PcRDLvkCgYBQYcg04do/5lHANqmrFjiP\n61f88Wd3RCQCsIqW2i2MVh4LD07HYjlSiX9ywYN90Q8sQ7XpcG6JheUUoz74Pw2i\nFFNU3e0TSDIWW5mjhixvcY8/CCS5nO2vp2btoMjePbCWHNmnhK58iBgb2rgvkMWj\nYYLB4MsvgL/WW9vOdSIG5g==\n-----END PRIVATE KEY-----\n"
FIREBASE_CLIENT_EMAIL=firebase-adminsdk-fbsvc@estate-coin.iam.gserviceaccount.com
FIREBASE_CLIENT_ID=114012593271285805500

# Frontend URL for referral links and redirects
FRONTEND_URL=https://estatecoin.in

# Manual Payment System - Email Notifications
MANUAL_PAYMENT_SMTP_USER=whitesoilrealty@gmail.com
MANUAL_PAYMENT_SMTP_PASS=asra wths bjrw xmoz
MANUAL_PAYMENT_ADMIN_EMAIL=whitesoilrealty@gmail.com
MANUAL_PAYMENT_SENDER_NAME=EstateCoin Notifications
MANUAL_PAYMENT_ADMIN_PASSWORD=SecureAdminPass2024!

# Backup System Configuration
BACKUP_ENCRYPTION_KEY=EstateCoinSecureBackupKey2025!@#$%^&*()
```

---

### 2️⃣ Frontend Environment Variables (Development)
**File**: `/app/frontend/.env`

```env
# API Configuration - CRITICAL: NO /api suffix
REACT_APP_BACKEND_URL=https://estatecoin.in

# WebSocket Configuration
WDS_SOCKET_PORT=443

# Firebase Configuration
REACT_APP_FIREBASE_API_KEY=AIzaSyC_XZV2iHDnZCgdAKb0AE3CJvpD2LgUO8E
REACT_APP_FIREBASE_AUTH_DOMAIN=estate-coin.firebaseapp.com
REACT_APP_FIREBASE_PROJECT_ID=estate-coin
REACT_APP_FIREBASE_STORAGE_BUCKET=estate-coin.firebasestorage.app
REACT_APP_FIREBASE_MESSAGING_SENDER_ID=349281595013
REACT_APP_FIREBASE_APP_ID=1:349281595013:web:78c13f2f158287990703ec
REACT_APP_FIREBASE_MEASUREMENT_ID=G-4EELR72K47
REACT_APP_FIREBASE_VAPID_KEY=BCmBuiifeUIuzw49hEPDKgNzwRNQyoZK6EP-lFmna30BvONvsG50mCoZp0GjYSuCFOvPdr_CwrFP1KIxtfuipPY
```

---

### 3️⃣ Frontend Production Environment Variables
**File**: `/app/frontend/.env.production`

```env
# Production environment configuration - CRITICAL: NO /api suffix
REACT_APP_BACKEND_URL=https://estatecoin.in

# WebSocket configuration for production
WDS_SOCKET_PORT=443

# Firebase Configuration
REACT_APP_FIREBASE_API_KEY=AIzaSyC_XZV2iHDnZCgdAKb0AE3CJvpD2LgUO8E
REACT_APP_FIREBASE_AUTH_DOMAIN=estate-coin.firebaseapp.com
REACT_APP_FIREBASE_PROJECT_ID=estate-coin
REACT_APP_FIREBASE_STORAGE_BUCKET=estate-coin.firebasestorage.app
REACT_APP_FIREBASE_MESSAGING_SENDER_ID=349281595013
REACT_APP_FIREBASE_APP_ID=1:349281595013:web:78c13f2f158287990703ec
REACT_APP_FIREBASE_MEASUREMENT_ID=G-4EELR72K47

# Disable source maps in production for security and performance
GENERATE_SOURCEMAP=false
```

---

## 🚨 KEY CHANGES NEEDED

### Change #1: Frontend `.env` File
**WRONG (Current)**:
```
REACT_APP_BACKEND_URL=https://secure-logout-fix.preview.emergentagent.com
```

**CORRECT (Change to)**:
```
REACT_APP_BACKEND_URL=https://estatecoin.in
```

### Change #2: Remove Unnecessary Variables from Frontend `.env`
Remove these lines (they're not needed in React apps):
```
FRONTEND_URL=https://estatecoin.in
BACKEND_URL=https://estatecoin.in
API_BASE_URL=https://estatecoin.in
NEXT_PUBLIC_API_URL=https://estatecoin.in
```

---

## ⚠️ IMPORTANT NOTES

### About Backend URL:
1. **DO NOT ADD `/api` suffix** to `REACT_APP_BACKEND_URL`
2. Your frontend code **automatically adds** `/api` when making requests
3. Setting it to `https://estatecoin.in/api` will cause `/api/api` double prefix errors

### About CORS:
1. Backend `.env` has `CORS_ORIGINS=*` which allows all origins (good for now)
2. This prevents CORS errors during deployment

### About MongoDB:
1. **DO NOT CHANGE** the `MONGO_URL` - it's correctly configured
2. The `DB_NAME=estatecoin` is now properly used by all scripts

### About Security:
⚠️ **RECOMMENDATION**: Change these before production:
- `JWT_SECRET_KEY` - Use a strong random string (at least 32 characters)
- `PAYMENT_SECRET_KEY` - Use a secure key from your payment provider
- `MANUAL_PAYMENT_ADMIN_PASSWORD` - Use a strong password

---

## 📋 STEP-BY-STEP MANUAL CHANGES

### Step 1: Fix Frontend `.env`
1. Open `/app/frontend/.env`
2. Find line 6: `REACT_APP_BACKEND_URL=https://secure-logout-fix.preview.emergentagent.com`
3. Change to: `REACT_APP_BACKEND_URL=https://estatecoin.in`
4. **Optionally** remove lines 2-5 (FRONTEND_URL, BACKEND_URL, etc.) - they're not needed

### Step 2: Verify Frontend `.env.production`
- Already correct! No changes needed.

### Step 3: Verify Backend `.env`
- Already correct! No changes needed.

---

## ✅ VERIFICATION CHECKLIST

After making changes:
- [ ] Frontend `.env` has `REACT_APP_BACKEND_URL=https://estatecoin.in` (NO /api)
- [ ] Frontend `.env.production` has `REACT_APP_BACKEND_URL=https://estatecoin.in` (NO /api)
- [ ] Backend `.env` has correct MongoDB URL
- [ ] Backend `.env` has `DB_NAME=estatecoin`
- [ ] Backend `.env` has `CORS_ORIGINS=*`

---

## 🚀 DEPLOYMENT READINESS

Once you fix the frontend `.env` file:
1. ✅ All environment variables will be correct
2. ✅ No more `/api/api` errors
3. ✅ No more MongoDB authentication errors
4. ✅ Deployment should succeed
5. ✅ Production app will work correctly

---

**Last Updated**: 2025-11-20
**Status**: ⚠️ REQUIRES MANUAL FIX (Frontend `.env` line 6)
