# WebSocket Deployment Guide for Emergent Platform

## ✅ Current Status

**WebSocket Implementation**: ✅ **WORKING**
- Backend endpoint: `/ws/trading/{property_id}` - ✅ Configured
- Frontend client: `PropertyTradingInterface.jsx` - ✅ Configured  
- Connection test: ✅ **ALL TESTS PASSED (3/3)**
- Fallback mechanism: ✅ HTTP polling enabled

## 🎯 What You Need to Do

To enable WebSocket proxying on the Emergent platform, follow these steps:

### Step 1: Contact Emergent Support

Request WebSocket proxy configuration for your deployment with the following details:

**Subject**: Enable WebSocket Proxying for EstateCoin Application

**Request Details**:
```
Application: EstateCoin (estatecoin.in / userauth-fix.preview.emergentagent.com)
Job ID: e64b5a8c-d126-4958-9380-bb337cfa6455

WebSocket Configuration Needed:
- Path: /ws/trading/*
- Backend Port: 8001
- Protocol: wss:// (WebSocket Secure)
- Timeout: 3600 seconds
- Ping Interval: 30 seconds

Purpose: Real-time trading updates for property trading interface
```

### Step 2: Verify Configuration Files

Ensure these configuration files are present in your deployment:

#### File 1: `/app/websocket-config.json`
```json
{
  "websocket": {
    "enabled": true,
    "paths": ["/ws/trading/*"],
    "proxy": {
      "timeout": 3600,
      "ping_interval": 30,
      "ping_timeout": 10
    }
  }
}
```
✅ **Status**: Created

#### File 2: `/app/emergent-websocket.config.json`
✅ **Status**: Created with full configuration

### Step 3: Deploy Application

Once Emergent support confirms WebSocket proxying is enabled:

1. **Deploy the application**:
   ```bash
   # Use Emergent platform's deploy feature
   # or your deployment command
   ```

2. **Verify environment variables**:
   - Frontend: `REACT_APP_BACKEND_URL` should use `https://` (not `http://`)
   - Backend: No changes needed

3. **Check WebSocket URL construction**:
   - HTTP backend → `ws://domain.com/ws/trading/{id}`
   - HTTPS backend → `wss://domain.com/ws/trading/{id}`
   - Current: ✅ Automatically handled in code

### Step 4: Test WebSocket Connection

After deployment, verify WebSocket is working:

#### Browser Test (Recommended)
1. Navigate to any property trading page
2. Open Chrome DevTools (F12)
3. Go to **Network** tab
4. Filter by **WS** (WebSocket)
5. Look for: `wss://your-domain.com/ws/trading/{property_id}`
6. Status should show: **101 Switching Protocols**
7. Check **Messages** tab for real-time updates

**Expected WebSocket URL**:
```
wss://estatecoin.in/ws/trading/70b743e0-1819-4608-8696-f3872feef2c7
```
or
```
wss://userauth-fix.preview.emergentagent.com/ws/trading/70b743e0-1819-4608-8696-f3872feef2c7
```

#### Console Test
Open browser console and check:
```javascript
// Should show WebSocket connection messages
// Look for: "WebSocket connected" or "Connecting to WebSocket: wss://..."
```

#### Curl Test (from server)
```bash
# If wscat is available
wscat -c wss://your-domain.com/ws/trading/test-property-id

# Expected response:
# Connected (press CTRL+C to quit)
```

### Step 5: Monitor and Verify

After deployment, monitor:

1. **Connection Success Rate**:
   - Check browser console for "WebSocket connected" messages
   - No "WebSocket connection failed" errors

2. **Fallback Behavior**:
   - If WebSocket fails, should fallback to HTTP polling
   - Console should show "Fallback to polling" message

3. **Real-Time Updates**:
   - Order book updates in real-time
   - New trades appear immediately
   - Price changes reflect instantly

## 🔧 Troubleshooting

### Issue 1: WebSocket Connection Refused
**Error**: `WebSocket connection to 'wss://...' failed`

**Solutions**:
- [ ] Verify WebSocket proxying is enabled on Emergent platform
- [ ] Check that path `/ws/trading/*` is configured
- [ ] Ensure backend is running on port 8001
- [ ] Verify HTTPS/WSS protocol is used (not HTTP/WS)

### Issue 2: 502 Bad Gateway
**Error**: `502 Bad Gateway` when connecting to WebSocket

**Solutions**:
- [ ] Backend service may be down - check: `sudo supervisorctl status backend`
- [ ] Restart backend: `sudo supervisorctl restart backend`
- [ ] Check backend logs: `tail -f /var/log/supervisor/backend.out.log`

### Issue 3: WebSocket Connects then Disconnects
**Error**: `WebSocket disconnected, reconnecting...`

**Solutions**:
- [ ] Check timeout settings (should be 3600s, not 60s)
- [ ] Verify ping/pong keep-alive is working
- [ ] Review backend logs for errors
- [ ] Check if property_id is valid

### Issue 4: CORS Errors
**Error**: `Cross-Origin Request Blocked`

**Solutions**:
- [ ] CORS is already configured in backend
- [ ] Verify WebSocket origin matches HTTP origin
- [ ] Check browser security settings

## 📊 WebSocket Architecture

```
┌─────────────────────┐
│   Browser (React)   │
│  Trading Interface  │
└──────────┬──────────┘
           │ wss://
           │ WebSocket Connection
           ▼
┌─────────────────────┐
│  Emergent Platform  │
│  Load Balancer      │
│  /Proxy             │
└──────────┬──────────┘
           │ WebSocket Upgrade
           │ Headers Required:
           │ - Upgrade: websocket
           │ - Connection: Upgrade
           ▼
┌─────────────────────┐
│  FastAPI Backend    │
│  Port: 8001         │
│  Endpoint:          │
│  /ws/trading/{id}   │
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│ ConnectionManager   │
│ (In-Memory Store)   │
│ Manages WebSocket   │
│ connections per     │
│ property            │
└─────────────────────┘
```

## 🎯 Configuration Requirements

### Proxy/Load Balancer Requirements

The Emergent platform proxy must support:

1. **HTTP/1.1 Upgrade**:
   ```
   Upgrade: websocket
   Connection: upgrade
   ```

2. **WebSocket Headers**:
   ```
   Sec-WebSocket-Key: [generated]
   Sec-WebSocket-Version: 13
   ```

3. **Timeout Configuration**:
   ```
   proxy_read_timeout: 3600s
   proxy_send_timeout: 3600s
   proxy_connect_timeout: 60s
   ```

4. **Keep-Alive**:
   ```
   proxy_http_version: 1.1
   Ping interval: 30 seconds
   ```

## 📝 Configuration Template for Emergent

If Emergent uses Nginx or similar, share this configuration:

```nginx
location /ws/trading/ {
    proxy_pass http://localhost:8001;
    proxy_http_version 1.1;
    
    # WebSocket upgrade headers
    proxy_set_header Upgrade $http_upgrade;
    proxy_set_header Connection "upgrade";
    
    # Standard proxy headers
    proxy_set_header Host $host;
    proxy_set_header X-Real-IP $remote_addr;
    proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    proxy_set_header X-Forwarded-Proto $scheme;
    
    # WebSocket timeout settings
    proxy_read_timeout 3600s;
    proxy_send_timeout 3600s;
    proxy_connect_timeout 60s;
    
    # Buffering off for WebSocket
    proxy_buffering off;
}
```

## ✅ Verification Checklist

Before considering WebSocket deployment complete:

- [ ] Emergent support confirms WebSocket proxying is enabled
- [ ] Configuration files are deployed
- [ ] Application is deployed with HTTPS enabled
- [ ] WebSocket URL uses `wss://` protocol
- [ ] Browser DevTools shows "101 Switching Protocols"
- [ ] Real-time messages are visible in Network → WS → Messages
- [ ] No connection errors in browser console
- [ ] Fallback to HTTP polling works if WebSocket fails
- [ ] Multiple users can connect simultaneously
- [ ] Connection remains stable for extended periods
- [ ] Reconnection works after temporary disconnection

## 🎉 Success Indicators

You'll know WebSocket is working when:

1. ✅ Browser console shows: `"WebSocket connected"`
2. ✅ Network tab shows: WebSocket connection with green status
3. ✅ Messages tab shows: Real-time order book updates
4. ✅ No polling requests to `/api/orders/book/` or `/api/trades/recent/`
5. ✅ Trading interface updates in real-time without page refresh

## 📞 Support

### Emergent Platform Support
For WebSocket configuration assistance:
- Contact Emergent support team
- Reference this guide and configuration files
- Provide Job ID: `e64b5a8c-d126-4958-9380-bb337cfa6455`

### Application Issues
For WebSocket functionality issues:
- Check backend logs: `/var/log/supervisor/backend.out.log`
- Review browser console errors
- Test local WebSocket: `python3 /app/backend/test_websocket.py`

## 📚 Additional Resources

- **Configuration Files**:
  - `/app/WEBSOCKET_CONFIGURATION.md` - Detailed technical documentation
  - `/app/emergent-websocket.config.json` - Full configuration
  - `/app/websocket-config.json` - Basic configuration

- **Test Files**:
  - `/app/backend/test_websocket.py` - WebSocket testing script

- **Source Code**:
  - Backend: `/app/backend/server.py` (lines 6400-6426)
  - Frontend: `/app/frontend/src/pages/PropertyTradingInterface.jsx` (lines 67-103)

---

## Summary

✅ **WebSocket is implemented and tested**
✅ **Configuration files are ready**
✅ **Fallback mechanism is in place**
⏳ **Awaiting Emergent platform WebSocket proxy enablement**

**Next Action**: Contact Emergent support to enable WebSocket proxying for path `/ws/trading/*`

Once enabled, WebSocket will provide:
- ⚡ Real-time order book updates
- ⚡ Instant trade notifications
- ⚡ Live price updates
- ⚡ Enhanced user experience on trading interface

**Status**: Ready for deployment with WebSocket support! 🚀
