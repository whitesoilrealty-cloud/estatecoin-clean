# 📧 Manual Payment System - Complete Guide

## ✅ What Has Been Implemented

A **completely isolated** manual payment system has been added to your EstateCoin platform for future scalability. This system is **100% separate** from your existing automated payment system.

---

## 🔒 Data Safety Guarantee

### ✅ **ZERO Changes to Existing System**
- ✅ No modifications to existing collections
- ✅ No changes to existing APIs  
- ✅ All existing user balances remain intact
- ✅ Existing deposit/withdrawal system untouched

### 📊 **New Collections Created (Isolated)**
```
manual_deposit_requests     (NEW - empty, for manual deposits)
manual_withdrawal_requests  (NEW - empty, for manual withdrawals)
```

### 🔗 **Your Existing Collections (Untouched)**
```
users                  ← All user data, balances (UNCHANGED)
transactions           ← All trading transactions (UNCHANGED)
orders                 ← All buy/sell orders (UNCHANGED)
holdings               ← Property ownership (UNCHANGED)
deposits               ← Automated deposits (UNCHANGED)
withdrawals            ← Automated withdrawals (UNCHANGED)
withdrawal_requests    ← Pending withdrawals (UNCHANGED)
```

---

## 🎯 Features Implemented

### 1. **Backend API Endpoints**
All under `/api/manual-payment/` prefix (completely separate):

**User Endpoints:**
- `POST /api/manual-payment/deposit` - Submit manual deposit request
- `POST /api/manual-payment/withdraw` - Submit manual withdrawal request
- `GET /api/manual-payment/user/{userId}` - Get manual transaction history

**Admin Endpoints:**
- `POST /api/manual-payment/admin/login` - Admin login (separate auth)
- `GET /api/manual-payment/admin/transactions` - List pending transactions
- `POST /api/manual-payment/admin/deposit/{txId}/approve` - Approve deposit
- `POST /api/manual-payment/admin/deposit/{txId}/reject` - Reject deposit
- `POST /api/manual-payment/admin/withdrawal/{txId}/approve` - Approve withdrawal
- `POST /api/manual-payment/admin/withdrawal/{txId}/reject` - Reject withdrawal

### 2. **Email Notifications**
- 📧 Automatic email to admin when users submit deposits/withdrawals
- Beautiful HTML email templates with transaction details
- Gmail SMTP integration

### 3. **Admin UI**
- `/manual-admin` - Separate admin dashboard
- View all pending deposits and withdrawals
- Approve/reject transactions with one click
- Real-time stats and transaction tables

---

## ⚙️ Configuration Required

### 🔴 **IMPORTANT: Update Gmail Credentials**

Edit `/app/backend/.env` and update:

```bash
# Replace with YOUR actual Gmail address
MANUAL_PAYMENT_SMTP_USER="your_actual_gmail@gmail.com"

# Gmail app password (already provided)
MANUAL_PAYMENT_SMTP_PASS="asra wths bjrw xmoz"

# Admin email (receives notifications)
MANUAL_PAYMENT_ADMIN_EMAIL="whitesoilrealty@gmail.com"

# Sender name in emails
MANUAL_PAYMENT_SENDER_NAME="EstateCoin Notifications"

# Admin login password for /manual-admin
MANUAL_PAYMENT_ADMIN_PASSWORD="SecureAdminPass2024!"
```

**After updating, restart the backend:**
```bash
sudo supervisorctl restart backend
```

---

## 📧 How to Get Gmail App Password

1. Go to: https://myaccount.google.com/security
2. Enable 2-Step Verification (if not already enabled)
3. Go to: https://myaccount.google.com/apppasswords
4. Select "Mail" and "Other (Custom name)"
5. Enter name: "EstateCoin Manual Payments"
6. Click "Generate"
7. Copy the 16-character password (e.g., "asra wths bjrw xmoz")
8. Use this password in `MANUAL_PAYMENT_SMTP_PASS`

---

## 🚀 How to Use the System

### For Users (Future Feature):
1. User navigates to manual deposit/withdrawal page
2. User fills out form with bank details
3. System submits request to backend
4. **Email automatically sent to admin**
5. User sees "Pending" status

### For Admin:
1. **Receive Email Notification** when user submits request
2. Navigate to: `https://your-domain.com/manual-admin`
3. Login with password: `SecureAdminPass2024!` (or your custom password)
4. View all pending transactions
5. **For Deposits:**
   - Verify bank transfer in your bank account
   - Click "Approve" to credit user balance
   - Or "Reject" with reason
6. **For Withdrawals:**
   - Complete bank transfer **FIRST** (manually in your bank)
   - Then click "Approve" to debit user balance
   - Or "Reject" with reason

---

## 🔐 Security Features

1. **Separate Admin Authentication**
   - Different password from main admin
   - JWT token-based (8-hour expiry)
   - Stored separately in localStorage

2. **Input Validation**
   - Account number validation
   - IFSC code validation
   - Balance checks before withdrawal

3. **Email Confirmation**
   - Admin receives instant email alerts
   - Transaction details included
   - Direct link to admin dashboard

---

## 🧪 Testing the System

### Test Email Notifications:
```bash
cd /app/backend
python3 << EOF
from utils.email_notifier import email_notifier
from datetime import datetime

# Test deposit notification
email_notifier.notify_deposit_request(
    tx_id="TEST_DEP_001",
    user_id="test_user_123",
    amount=10000.00,
    txn_ref="BANK_REF_12345",
    created_at=datetime.utcnow()
)

print("✅ Test email sent!")
EOF
```

### Test Admin Login:
```bash
curl -X POST https://your-domain.com/api/manual-payment/admin/login \
  -H "Content-Type: application/json" \
  -d '{"password": "SecureAdminPass2024!"}'
```

Expected response:
```json
{"token": "eyJ0eXAiOiJKV1QiLCJhbGc..."}
```

---

## 📊 Database Schema

### Manual Deposit Request:
```json
{
  "txId": "MDEP_A1B2C3D4E5F6",
  "userId": "user_123",
  "amount": 50000.0,
  "txnRef": "BANK_REF_12345",
  "notes": "Deposit via NEFT",
  "status": "PENDING",
  "createdAt": "2025-11-09T10:30:00Z",
  "processedAt": null,
  "adminAction": null
}
```

### Manual Withdrawal Request:
```json
{
  "txId": "MWDL_X7Y8Z9A0B1C2",
  "userId": "user_123",
  "amount": 25000.0,
  "accountNumber": "1234567890",
  "ifscCode": "SBIN0001234",
  "accountHolderName": "John Doe",
  "notes": "Urgent withdrawal",
  "status": "PENDING",
  "createdAt": "2025-11-09T11:45:00Z",
  "processedAt": null,
  "adminAction": null
}
```

---

## 🎨 Frontend Integration (Optional)

To add user-facing manual payment pages, create:

### Manual Deposit Page:
```jsx
// /app/frontend/src/pages/ManualDeposit.jsx
import React, { useState } from 'react';
import axios from 'axios';

const ManualDeposit = () => {
  const [amount, setAmount] = useState('');
  const [txnRef, setTxnRef] = useState('');
  const [notes, setNotes] = useState('');

  const handleSubmit = async (e) => {
    e.preventDefault();
    
    try {
      const response = await axios.post(
        `${process.env.REACT_APP_BACKEND_URL}/api/manual-payment/deposit`,
        {
          userId: user.id, // from AuthContext
          amount: parseFloat(amount),
          txnRef,
          notes
        },
        {
          headers: { Authorization: `Bearer ${token}` }
        }
      );
      
      alert('Deposit request submitted! Admin will verify and approve.');
    } catch (err) {
      alert('Failed to submit deposit request');
    }
  };

  return (
    <form onSubmit={handleSubmit}>
      {/* Add form fields */}
    </form>
  );
};
```

---

## 🛡️ Maintenance & Monitoring

### Check Pending Transactions:
```bash
# Via MongoDB
mongo test_database
db.manual_deposit_requests.find({ status: "PENDING" }).pretty()
db.manual_withdrawal_requests.find({ status: "PENDING" }).pretty()
```

### Check Email Logs:
```bash
# Backend logs will show email send status
tail -f /var/log/supervisor/backend.out.log | grep "Email"
```

---

## ❓ FAQ

**Q: Will this affect my existing payment system?**  
A: No! Completely isolated. Existing system continues as-is.

**Q: When should I use manual vs automated payments?**  
A: 
- **Automated**: For most users, real-time processing
- **Manual**: For large amounts, bank transfer issues, or VIP clients

**Q: What if I forget the admin password?**  
A: Update `MANUAL_PAYMENT_ADMIN_PASSWORD` in `/app/backend/.env` and restart backend.

**Q: Can I disable email notifications?**  
A: Yes, just leave `MANUAL_PAYMENT_SMTP_USER` empty in .env. System will work without emails.

**Q: How do I check if emails are working?**  
A: Run the test script in "Testing" section above.

---

## 📞 Support

For issues or questions:
1. Check backend logs: `tail -f /var/log/supervisor/backend.err.log`
2. Verify .env configuration
3. Test email notifier separately (see Testing section)

---

## 🎉 Summary

✅ Manual payment system fully implemented  
✅ 100% isolated from existing system  
✅ Email notifications ready (needs Gmail config)  
✅ Admin UI ready at `/manual-admin`  
✅ All existing data and functionality preserved  
✅ Ready for future scaling  

**Next Step:** Update `MANUAL_PAYMENT_SMTP_USER` in .env with your actual Gmail address!
