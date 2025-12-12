# 🔐 EstateCoin Admin Access Guide

## ✅ ADMIN ACCOUNT SETUP COMPLETE

### Your Admin Credentials
- **📧 Email:** whitesoilrealty@gmail.com
- **🔑 Password:** 5841741123Aa@
- **👤 Role:** Admin
- **✅ Status:** Active & Verified

---

## 🌐 Admin Access URLs

### Production (Prioritized)
- **Admin Panel:** https://estatecoin.in/admin
- **Login Page:** https://estatecoin.in/login
- **Backend API:** https://estatecoin.in/api

### Preview Environment
- **Admin Panel:** https://secure-logout-fix.preview.emergentagent.com/admin
- **Login Page:** https://secure-logout-fix.preview.emergentagent.com/login
- **Backend API:** https://token-estate-2.emergent.host/api

---

## 🎯 Available Admin Routes

After logging in with your admin credentials, you'll have access to:

### 1. **Property Management** 
   - URL: `/admin/properties`
   - Add new properties
   - Edit existing properties
   - Manage property details

### 2. **NAV Management**
   - URL: `/admin/nav-management`
   - Update property NAV (Net Asset Value)
   - Adjust token prices
   - Track value appreciation

### 3. **Deposit Management**
   - URL: `/admin/deposits`
   - Accept/reject payment deposits
   - Track user deposits
   - Manage fund transfers

### 4. **KYC Verification**
   - URL: `/admin/kyc`
   - Review KYC applications
   - Verify user documents
   - Approve/reject verifications

### 5. **Order Management**
   - URL: `/admin/orders`
   - View all orders
   - Manage buy/sell requests
   - Track order execution

### 6. **Payment Settings**
   - URL: `/admin/payment-settings`
   - Configure payment gateway
   - Manage UPI/bank details
   - Set transaction limits

### 7. **Rental Income Distribution**
   - URL: `/admin/rental-income`
   - Distribute rental income to token holders
   - Schedule distributions
   - Track payment history

### 8. **Activity Logs**
   - URL: `/admin/logs`
   - View user activity
   - Track system events
   - Monitor transactions

---

## 📝 How to Login

### Step 1: Navigate to Login Page
Go to: https://estatecoin.in/login

### Step 2: Enter Your Credentials
- Email: `whitesoilrealty@gmail.com`
- Password: `5841741123Aa@`

### Step 3: Click "Login"
You'll be automatically redirected to the dashboard

### Step 4: Access Admin Panel
Click your profile dropdown → "Admin Panel" OR navigate directly to: https://estatecoin.in/admin

---

## ⚙️ Current Configuration Status

### ✅ Completed
- [x] Admin account created with your email
- [x] Password set to your specified password
- [x] Admin role assigned and verified
- [x] KYC auto-verified for admin access
- [x] REACT_APP_BACKEND_URL updated to https://estatecoin.in
- [x] Frontend configured for production
- [x] Backend API endpoints ready

### ⚠️ Deployment Configuration Required

For **production deployment** on Emergent platform, you need to:

1. **Set Environment Variable in Emergent Dashboard:**
   - Go to your deployment settings
   - Add/Update: `REACT_APP_BACKEND_URL=https://estatecoin.in`
   - Save and redeploy

2. **Domain Routing Verification:**
   - Ensure `estatecoin.in` points to the correct deployment
   - Verify SSL certificate is active
   - Test domain routing from external network

3. **MongoDB Atlas Configuration:**
   - Ensure production uses dedicated Atlas MongoDB
   - Update `MONGO_URL` in production environment
   - Verify database connection in production

---

## 🔒 Security Notes

1. **Change Password After First Login:**
   - Go to Profile Settings → Change Password
   - Use a strong, unique password
   - Enable Two-Factor Authentication if available

2. **Admin Account Security:**
   - Never share admin credentials
   - Use strong authentication methods
   - Regularly review admin activity logs

3. **Production Environment:**
   - Always use HTTPS (SSL/TLS enabled)
   - Keep JWT_SECRET_KEY secure
   - Monitor admin access logs

---

## 🛠️ Troubleshooting

### Issue: "Invalid Credentials" Error
**Solution:** 
- Verify email: `whitesoilrealty@gmail.com`
- Verify password: `5841741123Aa@`
- Check CAPS LOCK is OFF
- Clear browser cache and cookies

### Issue: "Access Denied" to Admin Routes
**Solution:**
- Verify you're logged in
- Check your account has "admin" role
- Contact support if role is not assigned

### Issue: "Backend Connection Error"
**Solution:**
- Verify REACT_APP_BACKEND_URL is set correctly
- Check backend service is running
- Verify network connectivity

### Issue: Domain Not Loading
**Solution:**
- Check domain DNS settings
- Verify deployment is active in Emergent
- Check SSL certificate status

---

## 📞 Support

If you encounter any issues:

1. **Check this document** for troubleshooting steps
2. **Verify environment variables** are set correctly
3. **Test on preview environment** first (estatecoin-2.preview.emergentagent.com)
4. **Contact Emergent Support** for deployment-specific issues

---

## 🚀 Next Steps

1. ✅ **Login to Production**: https://estatecoin.in/login
2. ✅ **Access Admin Panel**: https://estatecoin.in/admin
3. 🔄 **Set Environment Variables** in Emergent deployment settings
4. 🔄 **Test All Admin Features** in production
5. 🔄 **Set Up Firebase Push Notifications** (separate guide available)

---

**Generated on:** October 28, 2025
**Admin Account:** whitesoilrealty@gmail.com
**Environment:** Production Priority
