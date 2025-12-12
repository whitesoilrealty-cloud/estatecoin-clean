# MongoDB Atlas Persistent Database Setup

## ✅ Configuration Complete

### Database Connection Details
- **Cluster:** cluster0.enz1gpp.mongodb.net
- **Database Name:** estatecoin
- **Connection Type:** MongoDB Atlas (Cloud)
- **Username:** whitesoilrealty_db_user
- **Connection String:** Configured in `/app/backend/.env`

### Environment Configuration
**File:** `/app/backend/.env`
```
MONGO_URL="mongodb+srv://whitesoilrealty_db_user:8ZFFQJjLXWJYNs39@cluster0.enz1gpp.mongodb.net/estatecoin?retryWrites=true&w=majority&appName=Cluster0"
DB_NAME="estatecoin"
```

## 🔒 Data Persistence Guarantees

### ✅ What Has Been Configured:
1. **Permanent Cloud Database:** All data is stored in MongoDB Atlas cloud
2. **No Local Database:** No local MongoDB instance is used
3. **No Data Reset on Deployment:** No scripts automatically clear or reset data
4. **Cross-Deployment Persistence:** Data survives all updates and restarts

### ✅ Verified Components:
1. **Backend Connection:** Uses `MONGO_URL` from environment variable
2. **Startup Scripts:** Only initialize admin account (non-destructive)
3. **All Utilities:** Use environment variable with fallback (won't affect production)

## 📊 Data Collections
The following collections will persist all data:
- `users` - User accounts, KYC, payment details
- `properties` - Real estate property listings
- `investments` - User property investments
- `orders` - Buy/sell orders
- `trades` - Executed trades
- `manual_deposits` - Manual deposit requests
- `manual_withdrawals` - Manual withdrawal requests
- `revenue_distributions` - Revenue distribution records
- `certificates` - Investment certificates
- `referral_earnings` - Referral tracking

## 🔧 Maintenance Notes

### Service Restarts
When restarting the backend service:
```bash
sudo supervisorctl restart backend
```
- Data remains intact
- No collections are dropped
- Existing records are preserved

### Data Safety
- **No automatic deletion:** No scheduled jobs clear data
- **No reset on deploy:** Deployment process doesn't affect database
- **Transaction integrity:** All writes use proper error handling

## 🚫 What Does NOT Reset Data

### Safe Operations:
- Backend service restart
- Frontend rebuild/restart
- Server updates
- Code deployments
- Application crashes and recovery

### Scripts That DO Clear Data (Manual Only):
The following scripts exist but are NOT run automatically:
- `seed_db.py` - Manual seeding (developer tool)
- `clear_all_activity.py` - Manual cleanup (admin tool)
- `restore_from_backup.py` - Manual restore operations

**These must be run manually and are not part of deployment.**

## ✅ Connection Status
- MongoDB Atlas connection: **ACTIVE**
- Database persistence: **ENABLED**
- Data loss prevention: **CONFIGURED**

## 📝 Last Updated
Configuration completed and verified on deployment.

---
**Status:** 🟢 Production-ready with persistent MongoDB Atlas storage
