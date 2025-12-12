# EstateCoin Production Deployment Configuration

## 🎯 Deployment Status: READY FOR PRODUCTION

Date: January 2025
Environment: Production (`estatecoin.in`)

---

## ✅ Configuration Complete

### Frontend Configuration
```
Domain: https://estatecoin.in
Backend API: https://api.estatecoin.in
Environment File: /app/frontend/.env
```

**Frontend .env Settings:**
```bash
REACT_APP_BACKEND_URL=https://api.estatecoin.in
WDS_SOCKET_PORT=443
```

### Backend Configuration
```
API Domain: https://api.estatecoin.in
Database: MongoDB Atlas
Environment File: /app/backend/.env
```

**Backend .env Settings:**
```bash
MONGO_URL="mongodb+srv://whitesoilrealty_db_user:***@cluster0.enz1gpp.mongodb.net/estatecoin?retryWrites=true&w=majority&appName=Cluster0"
DB_NAME="estatecoin"
CORS_ORIGINS="https://estatecoin.in,https://www.estatecoin.in,..."
FRONTEND_URL="https://estatecoin.in"
```

---

## 🔐 Database Configuration

### MongoDB Atlas Connection
- **Cluster**: cluster0.enz1gpp.mongodb.net
- **Database**: estatecoin
- **Type**: MongoDB Atlas (Cloud)
- **Persistence**: PERMANENT across all deployments
- **Fallback**: DISABLED (Atlas only)

### Database Validation
The backend performs strict validation on startup:
1. ✅ Blocks local MongoDB connections
2. ✅ Enforces MongoDB Atlas (*.mongodb.net)
3. ✅ Logs connection details
4. ✅ Displays "MongoDB connected to Atlas" message

---

## 🌐 CORS Configuration

The backend is configured to accept requests from:
- `https://estatecoin.in`
- `https://www.estatecoin.in`
- `https://api.estatecoin.in`
- `http://localhost:3000` (development)

---

## 👥 Admin Credentials

### Admin Account 1 (Primary)
```
Email: admin@estatecoin.com
Password: Admin@123456
Role: admin
```

### Admin Account 2 (Owner)
```
Email: whitesoilrealty@gmail.com
Password: 5841741123Aa@
Role: admin
```

**Note**: These accounts exist in the MongoDB Atlas database and will work once the domain is properly mapped.

---

## 🚀 Deployment Steps

### Prerequisites
- Domain `estatecoin.in` must point to the frontend service (port 3000)
- Subdomain `api.estatecoin.in` must point to the backend service (port 8001)
- Both domains must have valid SSL certificates

### Deployment Process

1. **Verify Current Configuration**
   ```bash
   # Check frontend env
   cat /app/frontend/.env | grep REACT_APP_BACKEND_URL
   
   # Check backend env
   cat /app/backend/.env | grep MONGO_URL
   ```

2. **Deploy to Production**
   - Use Emergent platform's deployment feature
   - Map `estatecoin.in` to this application
   - Ensure `api.estatecoin.in` points to backend service

3. **Verify Deployment**
   - Check backend logs for "MongoDB connected to Atlas" message
   - Test login at `https://estatecoin.in`
   - Verify API calls go to `https://api.estatecoin.in/api/*`

---

## ✅ Verification Checklist

After deployment, verify:

- [ ] Frontend loads at `https://estatecoin.in`
- [ ] Login page appears correctly
- [ ] Admin login works with credentials above
- [ ] Backend API responds at `https://api.estatecoin.in/api/health`
- [ ] MongoDB Atlas connection confirmed in logs
- [ ] User data loads correctly (properties, orders, trades)
- [ ] All transactions persist across page refreshes
- [ ] Manual payment system works
- [ ] Trading functionality works
- [ ] Admin panel accessible

---

## 🔍 Testing Commands

### Test Backend API Health
```bash
curl https://api.estatecoin.in/api/health
```

### Test Admin Login
```bash
curl -X POST https://api.estatecoin.in/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"admin@estatecoin.com","password":"Admin@123456"}'
```

### Check Backend Logs
```bash
tail -n 100 /var/log/supervisor/backend.out.log
```

---

## 📊 Database Statistics

Current database contains:
- Admin accounts: 2 (verified)
- Properties: (as per Atlas database)
- Users: (as per Atlas database)
- Orders: (as per Atlas database)
- Trades: (as per Atlas database)

All data is permanently stored in MongoDB Atlas and will persist across all deployments.

---

## 🚨 Important Notes

1. **Single Database Rule**: All environments use the SAME MongoDB Atlas cluster
2. **No Fallbacks**: Local MongoDB is strictly prohibited
3. **Data Persistence**: All data is permanent and shared across deployments
4. **URL Configuration**: Never hardcode URLs - always use environment variables
5. **API Prefix**: All backend routes must use `/api` prefix for proper routing

---

## 🔧 Troubleshooting

### Issue: Login fails on estatecoin.in
**Solution**: 
1. Verify domain mapping is correct
2. Check that `api.estatecoin.in` resolves properly
3. Verify CORS settings include the domain
4. Check browser console for CORS errors

### Issue: "MongoDB connected to Atlas" not showing
**Solution**:
1. Check backend logs: `tail -n 100 /var/log/supervisor/backend.out.log`
2. Verify MONGO_URL in backend/.env
3. Restart backend: `sudo supervisorctl restart backend`

### Issue: Frontend shows wrong backend URL
**Solution**:
1. Verify frontend/.env has correct REACT_APP_BACKEND_URL
2. Restart frontend: `sudo supervisorctl restart frontend`
3. Clear browser cache

---

## 📞 Support

If issues persist after deployment:
1. Check supervisor logs for both services
2. Verify DNS settings for both domains
3. Confirm SSL certificates are valid
4. Test API endpoints directly with curl

---

**Configuration Date**: January 13, 2025
**Status**: ✅ Ready for Production Deployment
**Next Step**: Deploy to `estatecoin.in` and `api.estatecoin.in`
