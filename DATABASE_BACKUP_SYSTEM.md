# Database Backup & Restore System

## Overview

Complete one-click backup and restore system for MongoDB Atlas database, providing double security for all your data.

---

## Features

### ✅ One-Click Backup
- Downloads complete database backup to your computer
- Includes ALL collections: users, properties, orders, trades, transactions, etc.
- JSON format for easy inspection and portability
- Timestamped filenames for organization

### ✅ One-Click Restore
- Upload backup file to restore complete database
- Replaces all current data with backup data
- Confirmation dialogs to prevent accidents
- Progress indicators during restore

### ✅ Database Statistics
- View current database status
- See document counts by collection
- Real-time statistics

---

## Access

**URL:** `/admin/database-backup`

**Requirements:**
- Admin account access
- Must be logged in with admin role

---

## How to Use

### Creating a Backup

1. **Navigate to Database Backup Page**
   - Go to `/admin/database-backup`
   - You'll see current database statistics

2. **Click "Download Full Backup"**
   - System creates complete backup of all collections
   - File downloads automatically to your computer
   - Filename format: `estatecoin_backup_YYYY-MM-DD.json`

3. **Store Backup Safely**
   - Save to secure location on your computer
   - Consider multiple backup locations
   - Keep backups before major changes/deployments

### Restoring from Backup

⚠️ **CRITICAL WARNING:** Restore will replace ALL current data!

1. **Create New Backup First**
   - ALWAYS backup current data before restoring
   - This ensures you can recover if needed

2. **Select Backup File**
   - Click "Choose File" in Restore section
   - Select your `.json` backup file
   - File name will be displayed

3. **Click "Restore from Backup"**
   - System will show warning confirmation
   - Confirm you understand the implications
   - Restore process begins

4. **Wait for Completion**
   - Do NOT close the page
   - Do NOT refresh the browser
   - Progress indicator shows status

5. **Verify Restore**
   - Check database statistics
   - Verify data is correct
   - Test critical functions

---

## What Gets Backed Up

### All Collections Including:

**User Data:**
- users (accounts, balances, KYC)
- user_tokens (holdings)
- user_activities (activity logs)
- deleted_users_log (deletion records)

**Trading Data:**
- properties (all property listings)
- orders (buy/sell orders)
- trades (executed trades)
- market_listings (marketplace data)

**Financial Data:**
- transactions (all transactions)
- deposits (not currently used)
- deposit_requests (deposit records)
- manual_deposit_requests (manual deposits)
- manual_withdrawal_requests (manual withdrawals)
- withdrawal_requests (withdrawal records)
- payments (payment records)

**Investment Data:**
- investments (user investments)
- revenue_distributions (rental income)
- certificates (investment certificates)
- referral_earnings (referral tracking)

**Administrative Data:**
- admin_transaction_history (admin actions)
- notifications (system notifications)
- user_notifications (user-specific notifications)
- security_alerts (security events)
- system_backups (backup metadata)

---

## Backend API Endpoints

### Download Backup
```
GET /api/admin/database/download-backup
```

**Response:** JSON file download

**Requirements:** Admin authentication

---

### Restore Backup
```
POST /api/admin/database/restore-backup
```

**Parameters:**
- `backup_file`: JSON file (form-data)
- `clear_existing`: boolean (default: true)

**Response:**
```json
{
  "success": true,
  "message": "Database restore completed",
  "statistics": {
    "collections_restored": 23,
    "documents_restored": 618,
    "collections_cleared": 23,
    "backup_date": "2025-11-10T12:00:00",
    "errors": []
  }
}
```

---

### Database Statistics
```
GET /api/admin/database/statistics
```

**Response:**
```json
{
  "success": true,
  "statistics": {
    "total_collections": 23,
    "total_documents": 618,
    "collections": {
      "users": 45,
      "properties": 4,
      "orders": 30,
      "trades": 56,
      ...
    }
  },
  "timestamp": "2025-11-10T12:00:00"
}
```

---

## Best Practices

### When to Backup:

1. **Before Deployments**
   - Always backup before deploying new code
   - Ensures you can rollback if needed

2. **Before Major Changes**
   - Before bulk operations
   - Before administrative actions
   - Before testing new features

3. **Regular Schedule**
   - Daily backups recommended
   - Before and after critical operations
   - After significant data updates

4. **Before Database Maintenance**
   - Before MongoDB Atlas maintenance
   - Before connection string changes
   - Before scaling operations

### Backup Storage:

1. **Multiple Locations**
   - Primary: Your local computer
   - Secondary: Cloud storage (Google Drive, Dropbox)
   - Tertiary: External drive

2. **Retention Policy**
   - Keep at least 7 days of daily backups
   - Keep monthly backups for 6 months
   - Keep critical milestone backups indefinitely

3. **Organization**
   - Use dated folders
   - Clear naming convention
   - Document what changed

### Security:

1. **Protect Backup Files**
   - Backups contain ALL user data
   - Store securely
   - Don't share publicly
   - Encrypt if needed

2. **Access Control**
   - Only admins can backup/restore
   - Audit backup operations
   - Monitor restore actions

---

## Disaster Recovery Scenarios

### Scenario 1: MongoDB Atlas Failure

**If MongoDB Atlas becomes unavailable:**

1. Wait for Atlas to recover (they have redundancy)
2. If extended outage, restore to new cluster:
   - Create new MongoDB Atlas cluster
   - Update connection string in `.env`
   - Use restore function with latest backup
   - Verify data integrity

### Scenario 2: Accidental Data Deletion

**If data is accidentally deleted:**

1. Stop all operations immediately
2. Download current state as backup (for comparison)
3. Locate most recent good backup
4. Restore from that backup
5. Verify data is correct
6. Resume operations

### Scenario 3: Deployment Rollback

**If deployment causes data issues:**

1. Identify pre-deployment backup
2. Review what changed
3. Restore to pre-deployment state
4. Fix deployment issues
5. Redeploy with corrections

---

## Technical Details

### Backup Format

JSON structure:
```json
{
  "backup_metadata": {
    "created_at": "2025-11-10T12:00:00",
    "database_name": "estatecoin",
    "backup_type": "full_database",
    "version": "2.0",
    "total_collections": 23,
    "total_documents": 618
  },
  "collections": {
    "users": [...],
    "properties": [...],
    "orders": [...],
    ...
  }
}
```

### Restore Process

1. **Validation**
   - Verify file is valid JSON
   - Check backup structure
   - Confirm backup metadata

2. **Clear Existing (Optional)**
   - Delete all documents from each collection
   - Skip system collections

3. **Restore Data**
   - Insert documents collection by collection
   - Handle errors gracefully
   - Track statistics

4. **Verification**
   - Count restored documents
   - Compare with backup metadata
   - Report any errors

---

## Files Modified

### Backend:
1. `/app/backend/utils/full_database_backup.py` - Backup/restore logic
2. `/app/backend/server.py` - API endpoints (lines 7180-7297)

### Frontend:
3. `/app/frontend/src/pages/AdminDatabaseBackup.jsx` - Admin UI
4. `/app/frontend/src/App.js` - Route configuration

---

## Monitoring

### Check Backup Success:
- File downloads successfully
- File size is reasonable (>100KB)
- File can be opened and viewed
- backup_metadata is present

### Check Restore Success:
- No errors in statistics
- Document counts match backup
- Critical data is accessible
- Application functions normally

---

## Troubleshooting

### Issue: Backup Takes Too Long
**Cause:** Large database
**Solution:** Normal for large databases, wait for completion

### Issue: Download Fails
**Cause:** Network or browser issue
**Solution:** Try again, check network, try different browser

### Issue: Restore Fails
**Cause:** Invalid backup file
**Solution:** Verify file is valid JSON, check file wasn't corrupted

### Issue: Restore Incomplete
**Cause:** Some collections failed
**Solution:** Check error messages, may need to restore manually

---

## Summary

✅ **Complete backup system implemented**  
✅ **One-click download to your computer**  
✅ **One-click restore from backup file**  
✅ **Real-time database statistics**  
✅ **Admin-only access with safety confirmations**  
✅ **Double security for MongoDB Atlas**

**You now have complete control over your database with easy backup and restore capabilities!**

---

**Last Updated:** November 10, 2025  
**Status:** ✅ Fully Operational
