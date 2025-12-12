# EstateCoin Auto-Update System

## Overview
EstateCoin now includes an automatic version update system that ensures all users see the latest version of the app without manual cache clearing.

## How It Works

### 1. **Service Worker Version Tracking**
- File: `/app/frontend/public/firebase-messaging-sw.js`
- Contains `SW_VERSION` constant that tracks service worker version
- When changed, forces all clients to update

### 2. **App Version Manager**
- File: `/app/frontend/src/utils/versionManager.js`
- Contains `APP_VERSION` constant
- Automatically checks for version changes every 30 seconds
- Clears caches and reloads when version mismatch detected

### 3. **Automatic Update Flow**
1. User visits site
2. Service Worker checks for updates every 10 seconds
3. If new version detected, shows toast notification
4. Automatically reloads page after 2 seconds
5. Version manager validates and clears old caches
6. User sees fresh content

## How to Deploy Updates

### Method 1: Change Service Worker Version (Recommended)
```javascript
// In: /app/frontend/public/firebase-messaging-sw.js
const SW_VERSION = 'v1.0.4'; // Change this number
```

### Method 2: Change App Version
```javascript
// In: /app/frontend/src/utils/versionManager.js
export const APP_VERSION = '1.0.4'; // Change this number
```

### Method 3: Change Both (Maximum Impact)
Change both version numbers for guaranteed update across all users.

## Update Checklist

When you make changes to the app:

1. ✅ Make your code changes
2. ✅ Increment version number:
   ```javascript
   const SW_VERSION = 'v1.0.X'; // Increment X
   ```
3. ✅ Save and commit changes
4. ✅ Deploy to server
5. ✅ Users will auto-update within 10-30 seconds

## Features

### Aggressive Update Checking
- Checks for updates every 10 seconds
- Much faster than standard PWA update intervals
- Ensures users see changes quickly

### Automatic Reload
- No user action required
- Shows 2-second notification before reload
- Seamless update experience

### Cache Busting
- Automatically clears old caches
- Removes stale service workers
- Forces fresh content load

### Version Tracking
- Logs current version to console
- Tracks version in localStorage
- Compares on every check

## Console Messages

Users will see these messages in browser console:

```
📱 EstateCoin App Version: 1.0.3
Service Worker registered
🔄 New version detected! Updating...
🔄 New service worker activated! Reloading...
```

## Troubleshooting

### Users Still See Old Version
1. Increment **both** version numbers
2. Wait 30 seconds for automatic update
3. Check browser console for version number

### Manual Force Update (for testing)
Open browser console and run:
```javascript
// Clear all caches and reload
caches.keys().then(names => {
  names.forEach(name => caches.delete(name));
  location.reload(true);
});
```

## Configuration

### Update Check Intervals

**Service Worker Update**: Every 10 seconds
```javascript
// In App.js
const updateInterval = setInterval(() => {
  registration.update();
}, 10000); // 10 seconds
```

**Version Check**: Every 30 seconds
```javascript
// In versionManager.js
setInterval(() => {
  checkVersionUpdate();
}, 30000); // 30 seconds
```

### Auto-Reload Delay

**Reload Delay**: 2 seconds after detection
```javascript
setTimeout(() => {
  window.location.reload();
}, 2000); // 2 seconds
```

## Best Practices

1. **Always increment version** when deploying changes
2. **Test in incognito mode** first to verify update
3. **Use semantic versioning**: Major.Minor.Patch (e.g., 1.2.3)
4. **Document version changes** in git commit messages
5. **Monitor console logs** during deployment

## Version History Format

```
v1.0.1 - Initial release
v1.0.2 - Added Holdings fix
v1.0.3 - Added Transactions Hub & Contact Us pages
v1.0.4 - Your next update
```

## Emergency Cache Clear

If users report seeing old content:

1. Increment version to a much higher number (e.g., 1.0.10)
2. Ask users to hard refresh (Ctrl+Shift+R)
3. System will auto-update within 30 seconds

## Technical Details

### Service Worker Lifecycle
1. **Install**: New SW installs with new version
2. **Activate**: Cleans up old caches
3. **Claim**: Takes control of all clients immediately
4. **Update**: Checks for new SW every 10 seconds

### Cache Strategy
- **API calls**: Never cached (always fresh)
- **HTML pages**: Network first (always fresh)
- **Static assets**: Cache first (images, fonts only)
- **Service Worker**: Auto-updates with version change

## Support

For issues or questions about the auto-update system, check:
- Browser console for version and update logs
- Service Worker registration in DevTools > Application
- Cache Storage in DevTools > Application > Cache Storage
