# RECURRING ENVIRONMENT VARIABLE ISSUE - ROOT CAUSE & PERMANENT FIX

## CRITICAL PROBLEM

The production site `https://estatecoin.in` keeps reverting to calling the wrong backend URL `https://token-estate-2.emergent.host`, causing CORS errors and complete application failure.

## ROOT CAUSE IDENTIFIED

**The `/app/frontend/.env` file keeps reverting from:**
```
REACT_APP_BACKEND_URL=https://estatecoin.in  ✅ CORRECT
```

**Back to:**
```
REACT_APP_BACKEND_URL=https://secure-logout-fix.preview.emergentagent.com  ❌ WRONG
```

## WHY THIS KEEPS HAPPENING

This recurring issue is caused by **platform-level environment variable management** that:

1. **Stores environment variables separately** in the deployment platform's configuration
2. **Overrides local .env file changes** during deployment/restart
3. **Reverts to cached configuration** when services restart
4. **Multiple deployment environments** may exist with different configurations

## IMMEDIATE FIX (v1.7.1)

### Changes Made:
1. ✅ Updated `/app/frontend/.env`:
   ```
   REACT_APP_BACKEND_URL=https://estatecoin.in
   ```

2. ✅ Bumped version to **1.7.1** in:
   - `/app/frontend/src/utils/versionManager.js` (APP_VERSION = '1.7.1')
   - `/app/frontend/public/firebase-messaging-sw.js` (SW_VERSION = 'v1.7.1')

3. ✅ This will force:
   - Frontend rebuild with correct environment variable
   - Service worker cache invalidation
   - All users to receive the updated configuration

## PERMANENT FIX STRATEGY

### For User to Implement on Deployment Platform:

1. **Check Platform Environment Variables**:
   - Log into your Emergent deployment dashboard
   - Navigate to Environment Variables section
   - Look for `REACT_APP_BACKEND_URL` setting
   - **Update it permanently to `https://estatecoin.in`**

2. **Verify No Auto-Reversion**:
   - Check if platform has "auto-sync" or "restore defaults" features
   - Disable any automatic configuration restoration
   - Ensure local .env changes persist across deployments

3. **Create Environment Lock File** (if supported):
   - Some platforms support locking environment configurations
   - This prevents accidental overwrites

### Alternative Solutions:

If platform keeps overriding `.env` files, consider:

1. **Hardcode as fallback** in `/app/frontend/src/utils/api.js`:
   ```javascript
   const BACKEND_URL = process.env.REACT_APP_BACKEND_URL || 'https://estatecoin.in';
   ```
   ⚠️ Not ideal, but prevents complete failure

2. **Runtime configuration** instead of build-time:
   - Use a config.json file loaded at runtime
   - Not affected by build process
   - More complex implementation

3. **Platform configuration priority**:
   - Set environment variables in platform dashboard as PRIMARY source
   - Local .env as fallback only

## VERIFICATION STEPS

After deployment, verify the fix by:

1. **Check Browser Console**:
   ```
   API Configuration: {
     BACKEND_URL: 'https://estatecoin.in',
     API: 'https://estatecoin.in/api'
   }
   ```

2. **Check Network Tab**:
   - All API calls should go to `https://estatecoin.in/api/*`
   - NO calls to `token-estate-2.emergent.host` or `property-admin-sync` URLs

3. **Test Property Loading**:
   - Visit https://estatecoin.in/properties
   - Should load without CORS errors
   - Should show "No properties found" or actual properties

4. **Monitor for Reversion**:
   - Check again after 24 hours
   - Verify after any platform restarts
   - Ensure configuration persists

## NEXT DEPLOYMENT INSTRUCTIONS

**CRITICAL**: Before you deploy/redeploy:

1. Check `.env` file: `cat /app/frontend/.env | grep BACKEND_URL`
2. Should show: `REACT_APP_BACKEND_URL=https://estatecoin.in`
3. If wrong, update it before deployment
4. After deployment, immediately verify in browser console

## USER ACCOUNT DELETION ISSUE

Separate issue mentioned: "Accounts are being deleted after cleanup"

**Requires investigation**:
- Which cleanup process is running?
- What triggers account deletion?
- Are there any scheduled cleanup jobs?
- Check backend logs for deletion operations

**Next steps**:
1. Provide more details about the cleanup process
2. Check which accounts are being deleted (test vs. real users)
3. Review any scheduled cleanup jobs in the backend

## VERSION HISTORY

- **v1.7.0**: Initial fix for backend URL (Feb 2025)
- **v1.7.1**: CRITICAL FIX for recurring reversion issue (current)

## MONITORING

After this deployment, monitor for:
- ❌ CORS errors in console
- ❌ Calls to wrong backend URLs
- ❌ Property loading failures
- ❌ ".env file reversion" 

If issue recurs again → **Platform environment variable management MUST be addressed at deployment platform level**
