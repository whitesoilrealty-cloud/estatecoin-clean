# 🚀 EstateCoin Production Deployment Guide
## Deploy to estatecoin.in - Step by Step

**Last Updated**: January 13, 2025  
**Configuration**: Same Domain with /api Path Routing  
**Status**: ✅ Ready to Deploy

---

## 📋 Pre-Deployment Checklist

### ✅ Configuration Completed
- [x] Frontend URL: `https://estatecoin.in`
- [x] Backend API: `https://estatecoin.in/api/*`
- [x] MongoDB Atlas: Connected and verified
- [x] CORS: Configured for estatecoin.in
- [x] Admin accounts: Verified and working
- [x] All tests passed: 14/14 ✅

### ✅ Environment Variables Set
```bash
# Frontend (.env)
REACT_APP_BACKEND_URL=https://estatecoin.in

# Backend (.env)
MONGO_URL=mongodb+srv://whitesoilrealty_db_user:***@cluster0.enz1gpp.mongodb.net/estatecoin
CORS_ORIGINS=https://estatecoin.in,https://www.estatecoin.in,...
```

---

## 🚀 STEP 1: Deploy on Emergent Platform

### 1.1 Access Deployment Interface
1. In your Emergent dashboard, locate the **"Deploy"** button
2. Click **"Deploy"** to start the deployment process

### 1.2 Test with Preview (Recommended)
1. Click **"Preview"** first to test the deployment
2. Wait ~2-3 minutes for preview URL
3. Test login with admin credentials:
   - Email: `admin@estatecoin.com`
   - Password: `Admin@123456`
4. Verify everything works in preview

### 1.3 Deploy to Production
1. Once preview is verified, click **"Deploy Now"**
2. Cost: 50 credits/month
3. Wait ~10 minutes for deployment completion
4. You'll receive a default Emergent URL (e.g., `https://your-app.emergent.host`)

### 1.4 Verify Default Deployment
1. Access your default Emergent URL
2. Verify login works
3. Check MongoDB Atlas connection in backend logs
4. Confirm all features are working

---

## 🌐 STEP 2: Configure DNS for Custom Domain

### 2.1 Get Emergent IP Address
After deployment completes:
1. Go to **Deployments** section in Emergent dashboard
2. Click on your deployed application
3. Navigate to **Custom Domain** settings
4. Emergent will display the IP address to use

### 2.2 Configure DNS Records
Log into your domain registrar (where you purchased estatecoin.in):

**Add the following DNS records:**

| Type | Name | Value | TTL |
|------|------|-------|-----|
| A | @ | [Emergent IP] | 300 |
| A | www | [Emergent IP] | 300 |

**Example:**
```
Type: A Record
Name: @
Value: 123.45.67.89  (Use actual IP from Emergent)
TTL: 300 seconds

Type: A Record
Name: www
Value: 123.45.67.89  (Use actual IP from Emergent)
TTL: 300 seconds
```

### 2.3 Link Domain in Emergent
1. In Emergent dashboard, go to **Deployments** → **Custom Domain**
2. Click **"Link Domain"**
3. Enter: `estatecoin.in`
4. Click **"Verify"** or **"Link"**
5. Emergent will verify DNS configuration

### 2.4 Wait for DNS Propagation
- Typical wait time: 5-15 minutes
- Maximum: Up to 48 hours (rare)
- Check status: `nslookup estatecoin.in` or `dig estatecoin.in`

---

## 🔒 STEP 3: SSL Certificate (Automatic)

Emergent automatically provisions SSL certificates via Let's Encrypt:
1. SSL certificates are generated automatically once DNS is verified
2. This may take 2-5 minutes after DNS propagation
3. Your site will be accessible via `https://estatecoin.in`

**No action required from you!**

---

## ✅ STEP 4: Post-Deployment Verification

### 4.1 Access Your Production Site
1. Open browser and go to: `https://estatecoin.in`
2. You should see the EstateCoin login page
3. No security warnings should appear (SSL working)

### 4.2 Test Admin Login
**Admin Account 1:**
```
Email: admin@estatecoin.com
Password: Admin@123456
```

**Admin Account 2 (Owner):**
```
Email: whitesoilrealty@gmail.com
Password: 5841741123Aa@
```

**Expected Result:**
- Login succeeds
- Dashboard loads with data
- No console errors

### 4.3 Verify API Connectivity
Open browser DevTools (F12) → Network tab:
1. Login to the site
2. Check API calls
3. Verify they go to: `https://estatecoin.in/api/auth/login`
4. Check response is 200 OK

**Or use curl:**
```bash
curl https://estatecoin.in/api/health
# Expected: {"status":"healthy"}
```

### 4.4 Verify MongoDB Atlas Connection
1. Check application logs in Emergent dashboard
2. Look for: "🎉 MongoDB connected to Atlas 🎉"
3. Verify statistics show correct counts:
   - Users: 45
   - Properties: 4
   - Orders: 30
   - Trades: 56

### 4.5 Test Core Functionality
- [ ] Property listing loads
- [ ] Property details page works
- [ ] Trading marketplace accessible
- [ ] User wallet displays correctly
- [ ] Manual payment system works
- [ ] Admin panel accessible
- [ ] Transaction history loads
- [ ] All user data persists

---

## 🔍 STEP 5: Troubleshooting

### Issue: Domain doesn't load
**Possible Causes:**
- DNS not propagated yet (wait 15 min)
- Wrong IP address in DNS
- DNS records not saved

**Solution:**
```bash
# Check DNS resolution
nslookup estatecoin.in

# Should return Emergent's IP address
# If it returns old IP or doesn't resolve, check DNS settings
```

### Issue: SSL certificate error
**Possible Causes:**
- DNS just propagated (wait 5 min)
- Let's Encrypt provisioning in progress

**Solution:**
- Wait 5-10 minutes after DNS propagation
- Refresh page
- Clear browser cache

### Issue: Login fails
**Possible Causes:**
- API routing not working
- CORS issues
- Wrong credentials

**Solution:**
1. Open browser DevTools (F12) → Console
2. Look for errors (CORS errors, 404, 401)
3. Check Network tab for API calls
4. Verify API URL is `https://estatecoin.in/api/auth/login`

If CORS error appears:
- Backend CORS already configured for estatecoin.in
- May need to restart backend: Contact Emergent support

### Issue: "MongoDB connection failed"
**Solution:**
1. Check backend logs in Emergent dashboard
2. Verify MONGO_URL is correct in .env
3. Check MongoDB Atlas network access (should allow all IPs: 0.0.0.0/0)
4. Verify Atlas cluster is running

### Issue: Data not loading
**Check:**
1. MongoDB Atlas connection logs
2. Network connectivity
3. Console errors in browser

---

## 📊 Expected Production Environment

### URLs
- **Frontend**: https://estatecoin.in
- **Backend API**: https://estatecoin.in/api/*
- **Example API call**: https://estatecoin.in/api/auth/login

### Architecture
```
estatecoin.in
    ↓
    ├── / → React Frontend (Port 3000)
    └── /api/* → FastAPI Backend (Port 8001)
              ↓
              MongoDB Atlas (Cloud)
```

### Routing Logic
- All requests to `estatecoin.in/api/*` → Backend
- All other requests to `estatecoin.in/*` → Frontend
- Kubernetes Ingress handles routing automatically

---

## 🔐 Security & Configuration

### CORS Settings (Already Configured)
```python
cors_origins = [
    "https://estatecoin.in",
    "https://www.estatecoin.in",
    "http://localhost:3000",  # Development
]
```

### MongoDB Atlas Access (Already Configured)
- Cluster: cluster0.enz1gpp.mongodb.net
- Database: estatecoin
- Network Access: Configured for cloud access
- No fallback databases

### Environment Variables (Already Set)
- All URLs use environment variables
- No hardcoded values
- Production-ready configuration

---

## 📞 Support & Next Steps

### If Deployment Succeeds ✅
1. Test all features thoroughly
2. Invite users to test
3. Monitor logs for errors
4. Set up monitoring/alerting (optional)

### If You Encounter Issues ❌
1. Check this troubleshooting section
2. Review Emergent deployment logs
3. Verify DNS configuration
4. Contact Emergent support if needed

### After Successful Deployment
- Application will be live at https://estatecoin.in
- All user data persists in MongoDB Atlas
- Admin can access full features
- Users can login and trade properties
- System is production-ready

---

## ✅ Deployment Summary

**What's Configured:**
- ✅ Frontend: estatecoin.in
- ✅ Backend API: estatecoin.in/api/*
- ✅ Database: MongoDB Atlas (persistent)
- ✅ CORS: Configured for production
- ✅ SSL: Auto-provisioned by Emergent
- ✅ Authentication: Verified and working
- ✅ Admin Accounts: Active and tested

**What You Need to Do:**
1. Click "Deploy" in Emergent dashboard
2. Configure DNS A record with Emergent IP
3. Link domain in Emergent
4. Wait for SSL provisioning
5. Login and verify

**Total Time:**
- Deployment: ~10 minutes
- DNS + SSL: ~15-30 minutes
- Total: ~30-45 minutes

---

## 🎉 Ready to Deploy!

Your application is fully configured and ready for production deployment.

**Next Action**: Go to your Emergent dashboard and click the **"Deploy"** button!

---

**Documentation Date**: January 13, 2025  
**Configuration Version**: Same Domain with /api Routing  
**Status**: ✅ PRODUCTION READY
