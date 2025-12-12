# Firebase reCAPTCHA Error Fix - "Hostname match not found"

## Error Description
```
Firebase: Hostname match not found (auth/captcha-check-failed)
```

This error occurs during the signup process when users try to complete the reCAPTCHA verification.

## Root Cause
The Firebase project is not configured to accept authentication requests from the domain being used. Firebase requires all domains to be explicitly authorized in the Firebase Console.

## Current Configuration

### Domains in Use
- **Preview Domain**: `wallet-repair.preview.emergentagent.com`
- **Custom Domain**: `estatecoin.in` (based on user screenshot)
- **Local Development**: `localhost`

### Firebase Project Details
- **Project ID**: `estate-coin`
- **Auth Domain**: `estate-coin.firebaseapp.com`

## Solution: Add Authorized Domains in Firebase Console

### Step 1: Access Firebase Console
1. Go to [Firebase Console](https://console.firebase.google.com/)
2. Select the **"estate-coin"** project

### Step 2: Navigate to Authentication Settings
1. Click on **"Authentication"** in the left sidebar
2. Click on the **"Settings"** tab
3. Scroll down to **"Authorized domains"** section

### Step 3: Add Required Domains

You need to add the following domains to the authorized list:

#### Domains to Add:
```
wallet-repair.preview.emergentagent.com
estatecoin.in
www.estatecoin.in
localhost
```

#### How to Add Each Domain:
1. Click **"Add domain"** button
2. Enter the domain name (without https:// or http://)
3. Click **"Add"**
4. Repeat for each domain listed above

### Step 4: Verify Configuration
After adding all domains, the authorized domains list should include:
- ✅ `wallet-repair.preview.emergentagent.com`
- ✅ `estatecoin.in`
- ✅ `www.estatecoin.in`
- ✅ `localhost`
- ✅ `estate-coin.firebaseapp.com` (default, should already be there)

## Testing After Configuration

### Test Signup Process:
1. Clear browser cache and cookies
2. Navigate to the signup page:
   - `https://secure-logout-fix.preview.emergentagent.com/signup`
   - OR `https://estatecoin.in/signup`
3. Fill in the signup form
4. Complete the reCAPTCHA verification
5. Click "Continue with OTP"

### Expected Behavior:
- ✅ reCAPTCHA should load without errors
- ✅ "I'm not a robot" checkbox should work
- ✅ OTP should be sent successfully
- ✅ No Firebase errors should appear

## Alternative Solution (If You Don't Have Firebase Console Access)

If you don't have access to the Firebase Console, you have two options:

### Option 1: Contact Firebase Project Owner
Request the project owner to add the domains to the authorized list following the steps above.

### Option 2: Use Backend OTP Instead
We can switch to a backend-based OTP system that doesn't rely on Firebase reCAPTCHA:

**Advantages:**
- No domain restrictions
- Full control over OTP generation and verification
- Better for production environments

**Implementation:**
- Already partially implemented in backend (`/app/backend/server.py`)
- Uses Resend API for sending OTPs via email
- No Firebase client-side configuration needed

## Common Issues and Troubleshooting

### Issue 1: Error Persists After Adding Domains
**Solution:**
- Wait 5-10 minutes for Firebase changes to propagate
- Clear browser cache completely
- Try in incognito/private browsing mode
- Check that you added the exact domain (no typos)

### Issue 2: "reCAPTCHA is changing its terms of service"
**Note:** This is a standard Firebase reCAPTCHA notice and is not related to the hostname error. The "Take action" link is informational.

### Issue 3: Multiple Firebase Projects
**Solution:**
- Ensure you're adding domains to the correct Firebase project (`estate-coin`)
- Verify the API key matches: `AIzaSyC_XZV2iHDnZCgdAKb0AE3CJvpD2LgUO8E`

### Issue 4: Domain with Port Number
**Note:**
- For `localhost`, you may need to add:
  - `localhost` (works for all ports)
  - OR specific ports like `localhost:3000`

## Technical Details

### Firebase Configuration (frontend/src/utils/firebase.js)
```javascript
const firebaseConfig = {
  apiKey: "AIzaSyC_XZV2iHDnZCgdAKb0AE3CJvpD2LgUO8E",
  authDomain: "estate-coin.firebaseapp.com",
  projectId: "estate-coin",
  storageBucket: "estate-coin.firebasestorage.app",
  messagingSenderId: "349281595013",
  appId: "1:349281595013:web:78c13f2f158287990703ec",
  measurementId: "G-4EELR72K47"
};
```

### reCAPTCHA Setup
The reCAPTCHA is initialized in the signup flow using:
```javascript
export const setupRecaptcha = (containerId) => {
  window.recaptchaVerifier = new RecaptchaVerifier(auth, containerId, {
    'size': 'normal',
    'callback': (response) => {
      console.log('reCAPTCHA solved', response);
    },
    'expired-callback': () => {
      console.log('reCAPTCHA expired');
    }
  });
};
```

## Visual Guide

### Firebase Console Steps:
```
Firebase Console
└── Select Project: "estate-coin"
    └── Authentication (left sidebar)
        └── Settings tab
            └── Authorized domains section
                └── Click "Add domain"
                    └── Enter domain name
                        └── Click "Add"
```

## Status After Fix

Once domains are added:
- ✅ Users can complete signup with reCAPTCHA
- ✅ OTP verification will work
- ✅ No more "Hostname match not found" errors
- ✅ Signup flow will complete successfully

## Additional Notes

### Security Considerations:
- Only add domains you control and trust
- Remove any test domains before production launch
- Keep the Firebase API key secure (though it's okay to be public for client-side apps)

### Production Checklist:
- [ ] Add production domain to Firebase authorized domains
- [ ] Test signup flow on production domain
- [ ] Remove any development domains from authorized list
- [ ] Enable App Check for additional security (optional)

## Need Help?

If you encounter issues:
1. Check Firebase Console → Authentication → Users to see if any registrations are coming through
2. Check browser console (F12) for detailed error messages
3. Verify network requests in browser DevTools → Network tab
4. Ensure you're using the correct Firebase project

## Quick Reference

**Error**: `Firebase: Hostname match not found (auth/captcha-check-failed)`
**Fix**: Add domain to Firebase Console → Authentication → Settings → Authorized domains
**Domains to Add**: 
- `wallet-repair.preview.emergentagent.com`
- `estatecoin.in`
- `www.estatecoin.in`
- `localhost`

---

**Next Steps**: After adding the domains in Firebase Console, test the signup process and verify that the reCAPTCHA works correctly.
