# CRITICAL FIXES SUMMARY - Version 1.7.1

## Issue #1: RECURRING BACKEND URL PROBLEM (FIXED)

### Problem:
Production site `https://estatecoin.in` was calling wrong backend URL `https://token-estate-2.emergent.host`, causing CORS errors and complete application failure.

### Root Cause:
The `/app/frontend/.env` file kept reverting from correct URL to wrong URL, likely due to **platform-level environment variable management** overriding local changes.

### Fix Applied (v1.7.1):
1. ✅ Corrected `/app/frontend/.env`:
   ```
   REACT_APP_BACKEND_URL=https://estatecoin.in
   ```

2. ✅ Bumped version to 1.7.1 in:
   - `versionManager.js` 
   - `firebase-messaging-sw.js`

3. ✅ Restarted frontend service

### What You Need to Do:
**CRITICAL**: To prevent this from happening again:

1. **Check Your Deployment Platform Dashboard**:
   - Look for "Environment Variables" or "Configuration" section
   - Find `REACT_APP_BACKEND_URL` setting
   - **Permanently set it to: `https://estatecoin.in`**
   - Save the configuration

2. **Redeploy the Application**:
   - Use your deployment platform's redeploy button
   - This will rebuild the frontend with the correct backend URL
   - Version 1.7.1 will force all users' browsers to clear cache

3. **Verify After Deployment**:
   - Visit https://estatecoin.in/properties
   - Open Browser Console (F12)
   - Check for this message:
     ```
     API Configuration: {
       BACKEND_URL: 'https://estatecoin.in',
       API: 'https://estatecoin.in/api'
     }
     ```
   - **Should NOT see any CORS errors**
   - **Should NOT see calls to `token-estate-2` or `property-admin-sync` URLs**

4. **Monitor for Reversion**:
   - Check again 24 hours after deployment
   - If it reverts again, there's a platform-level auto-sync feature that needs to be disabled

### Verification Checklist:
- [ ] .env file shows: `REACT_APP_BACKEND_URL=https://estatecoin.in`
- [ ] Platform dashboard environment variable is set to: `https://estatecoin.in`
- [ ] Application redeployed successfully
- [ ] No CORS errors in browser console
- [ ] Properties page loads correctly
- [ ] API calls go to correct backend (`https://estatecoin.in/api/*`)

---

## Issue #2: USER ACCOUNTS BEING DELETED

### What We Found:
There's a manual cleanup script at `/app/backend/cleanup_users.py` that:
- Deletes all non-admin users
- Keeps transaction records and properties
- Was likely run manually during testing

### Investigation Needed:
We need more information from you to diagnose why accounts are being deleted:

1. **When does this happen?**
   - After user signup?
   - After certain time period?
   - At specific times of day?
   - Randomly?

2. **Which accounts are affected?**
   - All new accounts?
   - Only specific users?
   - Test accounts or real users?

3. **Is anyone running the cleanup script?**
   - Check if anyone has access to run: `python /app/backend/cleanup_users.py`
   - This script must be run MANUALLY - it doesn't auto-execute

4. **Check Firebase Console**:
   - Are users being deleted from Firebase Authentication?
   - Check Firebase > Authentication > Users tab
   - Look for deletion activity in logs

5. **Check MongoDB directly**:
   - Connect to your MongoDB instance
   - Run: `db.users.find({role: {$ne: "admin"}}).count()`
   - See how many non-admin users exist

### What's NOT Causing Deletions:
- ✅ No automated cleanup jobs found
- ✅ No cron jobs configured
- ✅ Automation scheduler doesn't delete users (only processes investments)
- ✅ No scheduled deletion tasks

### Next Steps for Investigation:
1. **Enable MongoDB change logs**:
   - Track all delete operations
   - Identify who/what is deleting users

2. **Add user deletion logging in backend**:
   - Log every user deletion with timestamp and reason
   - Track calling source

3. **Check backend logs**:
   ```bash
   tail -f /var/log/supervisor/backend.*.log | grep -i "delete\|remove"
   ```

4. **Provide more details**:
   - Username/email of deleted account
   - Exact timestamp when deletion occurred
   - What actions were performed before deletion

---

## Files Modified in v1.7.1:

1. `/app/frontend/.env` - Corrected backend URL
2. `/app/frontend/src/utils/versionManager.js` - Version bump to 1.7.1
3. `/app/frontend/public/firebase-messaging-sw.js` - Cache version update to v1.7.1

---

## Important Notes:

### Backend URL Issue:
- This is a **DEPLOYMENT CONFIGURATION** issue, not a code issue
- Local .env changes won't persist if platform overrides them
- **Must fix at platform level** to prevent recurrence

### User Deletion Issue:
- Needs more investigation with specific details
- No automated deletion system found in codebase
- Likely manual script execution or external factor

---

## Support Resources:

### If Backend URL Reverts Again:
1. Document exact steps that caused reversion
2. Check platform's configuration management system
3. Contact platform support about environment variable persistence

### If User Deletions Continue:
1. Enable detailed logging
2. Monitor database operations
3. Check Firebase Authentication logs
4. Verify no external scripts/services have database access

---

## Testing Checklist Before Going Live:

- [ ] Backend URL is correct in browser console
- [ ] No CORS errors
- [ ] Properties page loads
- [ ] User signup works
- [ ] User login works
- [ ] New user data persists (check after 24 hours)
- [ ] Token purchases work
- [ ] Account remains active after cleanup (if run)

---

**Last Updated**: Version 1.7.1
**Status**: Backend URL fixed, User deletion investigation ongoing
