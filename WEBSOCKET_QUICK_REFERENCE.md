# WebSocket Quick Reference Card

## 🔌 Endpoint Information

| Item | Value |
|------|-------|
| **Backend Endpoint** | `/ws/trading/{property_id}` |
| **Backend Port** | 8001 |
| **Protocol (Local)** | `ws://` |
| **Protocol (Production)** | `wss://` |
| **Test Status** | ✅ ALL TESTS PASSED |

## 🌐 WebSocket URLs

### Local Development
```
ws://localhost:8001/ws/trading/{property_id}
```

### Production (Current Preview)
```
wss://userauth-fix.preview.emergentagent.com/ws/trading/{property_id}
```

### Production (Final Domain)
```
wss://estatecoin.in/ws/trading/{property_id}
```

## 🧪 Quick Test Commands

### Test Backend WebSocket (Local)
```bash
cd /app/backend
python3 test_websocket.py
```

### Test with wscat
```bash
wscat -c ws://localhost:8001/ws/trading/test-property-123
```

### Check Backend Status
```bash
sudo supervisorctl status backend
```

### View WebSocket Logs
```bash
tail -f /var/log/supervisor/backend.out.log | grep -i websocket
```

## 🔍 Browser Testing

### Chrome DevTools Steps
1. F12 → **Network** tab
2. Filter: **WS**
3. Navigate to trading page
4. Look for: `wss://...` connection
5. Status: **101 Switching Protocols**
6. Click connection → **Messages** tab

### Console Commands
```javascript
// Check WebSocket state
console.log(ws.current?.readyState);
// 0=CONNECTING, 1=OPEN, 2=CLOSING, 3=CLOSED
```

## ⚙️ Configuration Files

| File | Purpose | Location |
|------|---------|----------|
| `websocket-config.json` | Basic config | `/app/websocket-config.json` |
| `emergent-websocket.config.json` | Full config | `/app/emergent-websocket.config.json` |
| `WEBSOCKET_CONFIGURATION.md` | Technical docs | `/app/WEBSOCKET_CONFIGURATION.md` |
| `WEBSOCKET_DEPLOYMENT_GUIDE.md` | Deploy guide | `/app/WEBSOCKET_DEPLOYMENT_GUIDE.md` |

## 🚨 Common Issues & Quick Fixes

| Issue | Quick Fix |
|-------|-----------|
| Connection Refused | `sudo supervisorctl restart backend` |
| 502 Bad Gateway | Check backend: `sudo supervisorctl status backend` |
| CORS Error | Already configured - check domain matches |
| Timeout | Verify timeout is 3600s in proxy config |

## 📋 Deployment Checklist

- [ ] Contact Emergent support for WebSocket proxy
- [ ] Provide path: `/ws/trading/*`
- [ ] Backend port: 8001
- [ ] Timeout: 3600 seconds
- [ ] Deploy application
- [ ] Test in browser (DevTools → Network → WS)
- [ ] Verify "101 Switching Protocols" status
- [ ] Check real-time updates working
- [ ] Confirm fallback to polling if needed

## 🎯 Success Indicators

✅ Browser console: `"WebSocket connected"`
✅ Network tab: Green WebSocket status
✅ Messages tab: Real-time updates visible
✅ No polling requests to `/api/orders/book/`

## 📞 Support Contact

**For WebSocket Proxy Setup**:
Contact Emergent Platform Support

**Request Details**:
- Path: `/ws/trading/*`
- Port: 8001
- Timeout: 3600s
- Job ID: `e64b5a8c-d126-4958-9380-bb337cfa6455`

## 🔧 Code Locations

| Component | File | Lines |
|-----------|------|-------|
| Backend WS endpoint | `backend/server.py` | 6400-6426 |
| Frontend WS client | `frontend/src/pages/PropertyTradingInterface.jsx` | 67-103 |
| Connection Manager | `backend/server.py` | 94-119 |
| Test script | `backend/test_websocket.py` | Full file |

## ⚡ Performance Settings

| Setting | Value | Purpose |
|---------|-------|---------|
| Connection Timeout | 60s | Initial connection |
| Read Timeout | 3600s | Keep connection alive |
| Send Timeout | 3600s | Large message support |
| Ping Interval | 30s | Keep-alive check |
| Ping Timeout | 10s | Ping response wait |

## 🔐 Security

- ✅ CORS configured in backend
- ✅ WSS (secure) for production
- ⚠️ Authentication recommended (future)
- ⚠️ Rate limiting recommended (future)

---

**Quick Start**: Run `python3 /app/backend/test_websocket.py` to verify WebSocket is working!
