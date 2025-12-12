# 🔐 How to Login as Admin - Simple Guide

## Quick Steps:

### Step 1: Open Login Page
Go to: **http://localhost:3000/login**

### Step 2: Enter Admin Credentials
```
Email:    admin@estatecoin.com
Password: Admin@123456
```

### Step 3: Click "Login" Button
After successful login, you'll be redirected to the dashboard.

### Step 4: Access Admin Pages
Once logged in, you can access all admin pages directly:

#### Admin Page URLs (Copy & Paste):
```
http://localhost:3000/admin/properties         → Manage Properties
http://localhost:3000/admin/deposits           → Accept Payments
http://localhost:3000/admin/kyc                → Approve KYC
http://localhost:3000/admin/orders             → View Orders
http://localhost:3000/admin/payment-settings   → Payment Settings
http://localhost:3000/admin/rental-income      → Distribute Rental
http://localhost:3000/admin/logs               → View Logs
```

---

## Troubleshooting:

### If you see "Invalid email or password":
1. Make sure you're using: `admin@estatecoin.com`
2. Password is case-sensitive: `Admin@123456`
3. Check for extra spaces

### If you see "Access Denied" after logging in:
The admin role might not be set. Run this command:
```bash
cd /app/backend && python /tmp/reset_admin.py
```

### To reset admin password:
```bash
cd /app/backend && python /tmp/reset_admin.py
```

---

## What Happens After Login:

✅ You are now logged in as admin
✅ All admin pages are accessible
✅ Regular users will still see "Access Denied"
✅ Only you (admin) can access admin features

---

## Most Common Admin Tasks:

### 1. Accept Client Payment
```
1. Login as admin
2. Go to: http://localhost:3000/admin/deposits
3. Click "Approve" on payment request
4. Client balance updated automatically
```

### 2. Add New Property
```
1. Login as admin
2. Go to: http://localhost:3000/admin/properties
3. Click "Add New Property"
4. Fill in details and save
```

### 3. Approve KYC
```
1. Login as admin
2. Go to: http://localhost:3000/admin/kyc
3. Review details
4. Click "Approve"
```

---

## Security Notes:

⚠️ **Keep these credentials safe!**
⚠️ **Change password after first login** (recommended)
⚠️ **Only admin account can access these pages**

---

## Need Help?

If you're having trouble logging in:
1. Check the credentials are exactly: `admin@estatecoin.com` / `Admin@123456`
2. Make sure you're on the correct URL: `http://localhost:3000/login`
3. Try clearing your browser cache
4. Reset admin password using the command above

**All admin features work without any coding required!** ✅
