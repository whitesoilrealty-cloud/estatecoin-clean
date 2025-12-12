# 🔐 EstateCoin Admin Guide

## Admin Login Credentials

### Default Admin Account
- **Email:** `admin@estatecoin.com`
- **Username:** `admin`
- **Password:** `Admin@123456`
- **Login URL:** http://localhost:3000/login

⚠️ **IMPORTANT:** Change this password immediately after first login!

---

## 📋 Admin Dashboard Overview

After logging in, you have access to the following admin pages:

### 1. 🏢 Property Management (`/admin/properties`)
**Purpose:** Add, edit, and manage all properties without coding

**Features:**
- ✅ Add new properties with all details
- ✅ Edit existing properties
- ✅ Delete properties
- ✅ Upload property images
- ✅ Set token prices and availability
- ✅ Manage property status (active/inactive/funded)

**How to Add a Property:**
1. Go to `/admin/properties`
2. Click "Add New Property" button
3. Fill in details:
   - Property Name
   - Location
   - Type (Residential/Commercial/etc.)
   - Total Value
   - Token Price
   - Total Tokens
   - Annual Return %
   - Description
   - Image URL
4. Click "Save Property"

**How to Edit a Property:**
1. Find the property in the list
2. Click "Edit" button
3. Update any fields
4. Click "Update Property"

---

### 2. 💰 Payment Deposits Management (`/admin/deposits`)
**Purpose:** Accept and acknowledge client payments

**Features:**
- ✅ View all pending deposit requests
- ✅ See client payment proofs (screenshots/UPI IDs)
- ✅ Accept/Reject deposits
- ✅ Automatic balance credit on approval
- ✅ Filter by status (pending/approved/rejected)

**How to Accept a Payment:**
1. Go to `/admin/deposits`
2. Review the deposit request
3. Check the payment proof/screenshot
4. Verify UPI ID or bank details
5. Click "Approve" button
6. Client's balance is automatically credited

**How to Reject a Payment:**
1. Click "Reject" button
2. Add a reason (optional)
3. Client will be notified

---

### 3. 👤 KYC Management (`/admin/kyc`)
**Purpose:** Approve or reject client KYC submissions

**Features:**
- ✅ View all KYC requests (pending/verified/rejected)
- ✅ See Aadhar and PAN details
- ✅ Verify client information
- ✅ Approve/Reject KYC
- ✅ Filter by status

**How to Approve KYC:**
1. Go to `/admin/kyc`
2. Review client details
3. Verify Aadhar and PAN
4. Click "Approve" button
5. Client status changes to "Verified"

---

### 4. 📊 Orders Management (`/admin/orders`)
**Purpose:** View and manage all trading orders

**Features:**
- ✅ View all buy/sell orders
- ✅ See order status (pending/filled/cancelled)
- ✅ Monitor order history
- ✅ Cancel problematic orders
- ✅ Filter by property, user, or status

**How to Cancel an Order:**
1. Go to `/admin/orders`
2. Find the order
3. Click "Cancel Order" button
4. Confirm cancellation

---

### 5. ⚙️ Payment Gateway Settings (`/admin/payment-settings`)
**Purpose:** Update bank account details for deposits

**Features:**
- ✅ Update bank account number
- ✅ Update IFSC code
- ✅ Update account holder name
- ✅ Update UPI ID
- ✅ Add QR code for payments

**How to Update Payment Details:**
1. Go to `/admin/payment-settings`
2. Edit bank account details
3. Add/Update UPI ID
4. Upload new QR code (optional)
5. Click "Save Settings"

---

### 6. 💸 Rental Income Distribution (`/admin/rental-income`)
**Purpose:** Distribute monthly rental income to token holders

**Features:**
- ✅ View scheduled distributions
- ✅ Manually trigger distributions
- ✅ See distribution history
- ✅ Monitor per-property income
- ✅ Automatic proportional distribution

**How to Distribute Rental Income:**
1. Go to `/admin/rental-income`
2. Select property
3. Enter rental amount
4. Click "Distribute Now"
5. System automatically distributes proportionally to all token holders

**Note:** Automation can be set up for monthly distributions.

---

### 7. 📝 Activity Logs (`/admin/logs`)
**Purpose:** Monitor user signups, logins, and activity

**Features:**
- ✅ View all user signups
- ✅ View login history
- ✅ Export logs as CSV
- ✅ Track user activity
- ✅ Security monitoring

---

## 🔧 Common Admin Tasks

### Task 1: Add a New Property
```
1. Login as admin
2. Go to /admin/properties
3. Click "Add New Property"
4. Fill in all details
5. Save
```

### Task 2: Accept Client Payment
```
1. Login as admin
2. Go to /admin/deposits
3. Review payment proof
4. Click "Approve"
5. Client balance updated automatically
```

### Task 3: Verify Client KYC
```
1. Login as admin
2. Go to /admin/kyc
3. Check Aadhar & PAN details
4. Click "Approve" or "Reject"
```

### Task 4: Distribute Monthly Rental
```
1. Login as admin
2. Go to /admin/rental-income
3. Select property
4. Enter rental amount collected
5. Click "Distribute"
```

### Task 5: Update Bank Details
```
1. Login as admin
2. Go to /admin/payment-settings
3. Update account details
4. Save settings
```

---

## 🔐 Security Best Practices

1. **Change Default Password:** Immediately after first login
2. **Use Strong Password:** Minimum 12 characters with special characters
3. **Don't Share Credentials:** Keep admin access restricted
4. **Regular Monitoring:** Check logs regularly for suspicious activity
5. **Backup Database:** Regular backups of MongoDB

---

## 📞 Admin Support

If you need help with any admin functionality:
1. Check this guide first
2. Review the specific admin page instructions
3. All admin pages have clear UI with help text

---

## 🚀 Quick Start Checklist

- [ ] Login with default credentials
- [ ] Change admin password
- [ ] Add your first property
- [ ] Configure payment gateway settings
- [ ] Test deposit approval workflow
- [ ] Review all admin pages
- [ ] Bookmark admin URLs

---

## 📱 Admin Page URLs (Quick Reference)

```
http://localhost:3000/login                    → Login Page
http://localhost:3000/admin/properties         → Manage Properties
http://localhost:3000/admin/deposits           → Accept Payments
http://localhost:3000/admin/kyc                → Approve KYC
http://localhost:3000/admin/orders             → View Orders
http://localhost:3000/admin/payment-settings   → Payment Settings
http://localhost:3000/admin/rental-income      → Distribute Rental
http://localhost:3000/admin/logs               → View Logs
```

---

**All admin pages are fully functional without any coding required!** ✅
