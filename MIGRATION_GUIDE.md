# 🔄 MongoDB Migration Guide - EstateCoin Platform

## ⚠️ CRITICAL ISSUE
Your database data is being lost on every deployment because you're using a local MongoDB instance that resets. This guide will help you migrate to persistent MongoDB Atlas storage.

---

## 📦 What Has Been Backed Up

**Export Date:** ${new Date().toISOString()}

**Total Data Exported:**
- **619 documents** across **24 collections**
- **Backup File:** `/app/mongodb_backup.json` (0.68 MB)

### Collection Details:

| Collection | Documents | Description |
|-----------|-----------|-------------|
| transactions | 123 | User wallet transactions |
| investments | 103 | Property investments |
| deposit_requests | 67 | Deposit requests |
| trades | 56 | Property trades |
| certificates | 46 | Investment certificates |
| users | 45 | User accounts |
| orders | 30 | Trading orders |
| withdrawal_requests | 29 | Withdrawal requests |
| admin_transaction_history | 29 | Admin transaction log |
| user_activities | 22 | User activity tracking |
| revenue_distributions | 14 | Revenue distribution records |
| system_backups | 13 | System backup logs |
| user_tokens | 12 | User authentication tokens |
| manual_deposit_requests | 7 | Manual deposit requests |
| security_alerts | 5 | Security alert logs |
| notifications | 4 | User notifications |
| properties | 4 | Property listings |
| market_listings | 3 | Market listings |
| manual_withdrawal_requests | 3 | Manual withdrawal requests |
| payments | 1 | Payment records |
| deleted_users_log | 1 | Deleted user logs |
| user_notifications | 1 | User notification settings |
| re_registration_assistance | 1 | Re-registration data |
| deposits | 0 | Empty collection |

---

## 🚀 Migration Steps

### Step 1: Set Up MongoDB Atlas (Free Tier)

1. **Create Account:**
   - Go to: https://www.mongodb.com/cloud/atlas/register
   - Sign up with email or Google

2. **Create Cluster:**
   - Choose **M0 Free** tier (no credit card required)
   - Select cloud provider (AWS recommended)
   - Choose region closest to your users
   - Cluster name: `estatecoin-cluster` (or any name)

3. **Create Database User:**
   - Go to **Database Access** (left sidebar)
   - Click **Add New Database User**
   - Choose **Password** authentication
   - Username: `estatecoin_admin` (or any username)
   - Password: Generate strong password (save it!)
   - User Privileges: **Atlas admin**

4. **Whitelist IP Addresses:**
   - Go to **Network Access** (left sidebar)
   - Click **Add IP Address**
   - Click **Allow Access From Anywhere** (0.0.0.0/0)
   - Confirm

5. **Get Connection String:**
   - Go to **Database** (left sidebar)
   - Click **Connect** on your cluster
   - Choose **Connect your application**
   - Driver: **Python**, Version: **3.12 or later**
   - Copy connection string (looks like):
     ```
     mongodb+srv://estatecoin_admin:<password>@estatecoin-cluster.xxxxx.mongodb.net/?retryWrites=true&w=majority
     ```
   - Replace `<password>` with your actual password

---

### Step 2: Update Environment Configuration

Update `/app/backend/.env` file:

```bash
# OLD (local MongoDB - gets reset on deployment):
# MONGO_URL="mongodb://localhost:27017"

# NEW (persistent MongoDB Atlas):
MONGO_URL="mongodb+srv://estatecoin_admin:YOUR_PASSWORD@estatecoin-cluster.xxxxx.mongodb.net/?retryWrites=true&w=majority"

# Keep existing:
DB_NAME="test_database"
```

**Important:** Replace with your actual connection string!

---

### Step 3: Import Your Data

Run the import script:

```bash
cd /app
python3 import_mongodb_backup.py
```

Expected output:
```
🔗 Connecting to MongoDB...
✅ Successfully connected to MongoDB!

IMPORTING DATA
============================================================
✓ Imported  123 documents into 'transactions'
✓ Imported  103 documents into 'investments'
✓ Imported   67 documents into 'deposit_requests'
...
============================================================
✅ IMPORT COMPLETE
   Total documents imported: 619
============================================================
```

---

### Step 4: Restart Services

```bash
sudo supervisorctl restart backend
sudo supervisorctl restart frontend
```

---

### Step 5: Verify Data

1. **Check Backend Logs:**
   ```bash
   tail -n 50 /var/log/supervisor/backend.out.log
   ```

2. **Test API Connection:**
   - Log into the application
   - Check if user data is visible
   - Verify transaction history shows all records

---

## ✅ Verification Checklist

After migration, verify:

- [ ] Users can log in successfully
- [ ] User wallet balances are correct
- [ ] Transaction history displays all records
- [ ] Property investments are visible
- [ ] Trading functionality works
- [ ] Deposits and withdrawals are recorded
- [ ] Data persists after deployment/restart

---

## 🔐 Security Best Practices

1. **Never commit MongoDB credentials to Git**
   - Connection string should only be in `.env` file
   - `.env` is in `.gitignore`

2. **Use strong passwords**
   - MongoDB Atlas user password should be complex
   - Rotate credentials periodically

3. **Database backups**
   - MongoDB Atlas provides automatic backups
   - Keep local backup file (`mongodb_backup.json`) safe

4. **Network security**
   - For production, consider restricting IP access
   - Use VPN or specific IP ranges instead of 0.0.0.0/0

---

## 🆘 Troubleshooting

### Connection Error: "Authentication failed"
- Verify password in connection string is correct
- Ensure special characters in password are URL-encoded
- Check database user has proper privileges

### Connection Error: "Connection timeout"
- Verify IP whitelist includes 0.0.0.0/0
- Check if MongoDB Atlas cluster is active
- Ensure connection string is correct

### Import Script Fails
- Verify backend/.env has correct MONGO_URL
- Check if backup file exists: `/app/mongodb_backup.json`
- Ensure motor library is installed: `pip install motor`

### Data Not Showing After Import
- Restart backend service: `sudo supervisorctl restart backend`
- Check backend logs for errors
- Verify DB_NAME in .env matches your database

---

## 📝 Important Files

| File | Purpose |
|------|---------|
| `/app/mongodb_backup.json` | Full database backup (619 documents) |
| `/app/import_mongodb_backup.py` | Data import script |
| `/app/backend/.env` | Configuration file (update MONGO_URL here) |
| `/app/MIGRATION_GUIDE.md` | This guide |

---

## 🎯 Next Steps After Migration

1. **Test thoroughly** - Verify all functionality works
2. **Update deployment settings** - Ensure MONGO_URL is set in deployment environment
3. **Monitor** - Check logs after deployment
4. **Delete local backup** - After confirming data is safe in Atlas:
   ```bash
   rm /app/mongodb_backup.json
   ```

---

## 📞 Need Help?

- **MongoDB Atlas Support:** https://www.mongodb.com/docs/atlas/
- **Emergent Discord:** https://discord.gg/VzKfwCXC4A
- **MongoDB Connection String Guide:** https://www.mongodb.com/docs/manual/reference/connection-string/

---

**Last Updated:** $(date)
**Backup Size:** 0.68 MB (715,226 bytes)
**Total Documents:** 619
**Total Collections:** 24
