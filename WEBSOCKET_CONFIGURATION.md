# WebSocket Configuration for EstateCoin Platform

## Overview

EstateCoin uses WebSocket connections for real-time trading updates on the PropertyTradingInterface page. This document explains the WebSocket setup and configuration needed for the Emergent platform.

## WebSocket Endpoints

### Backend WebSocket Endpoint
**Endpoint**: `/ws/trading/{property_id}`
**Protocol**: WebSocket (ws:// or wss://)
**File**: `/app/backend/server.py` (lines 6400-6426)

```python
@app.websocket("/ws/trading/{property_id}")
async def trading_websocket(websocket: WebSocket, property_id: str):
    """WebSocket endpoint for real-time trading updates"""
    await ws_manager.connect(websocket, property_id)
```

### Frontend WebSocket Client
**File**: `/app/frontend/src/pages/PropertyTradingInterface.jsx` (lines 67-103)

**Connection Logic**:
```javascript
const backendUrl = process.env.REACT_APP_BACKEND_URL;
const wsProtocol = backendUrl.startsWith('https') ? 'wss:' : 'ws:';
const wsHost = backendUrl.replace('https://', '').replace('http://', '');
const wsUrl = `${wsProtocol}//${wsHost}/ws/trading/${id}`;
```

## WebSocket Features

### Real-Time Updates
1. **Order Book Updates**: Live buy/sell orders
2. **Trade Notifications**: New completed trades
3. **Price Updates**: Real-time token price changes
4. **Market Data**: Volume, high/low prices

### Fallback Mechanism
If WebSocket connection fails, the system automatically falls back to HTTP polling:
- Poll interval: 5 seconds
- Endpoints polled: `/api/orders/book/{property_id}`, `/api/trades/recent/{property_id}`

## Emergent Platform Configuration

### Required Configuration

For WebSocket proxying on Emergent platform, ensure the following:

#### 1. WebSocket Path Configuration
```json
{
  "websocket": {
    "enabled": true,
    "paths": ["/ws/trading/*"],
    "timeout": 3600,
    "ping_interval": 30
  }
}
```

#### 2. CORS Configuration (Already Configured)
Located in `/app/backend/server.py`:
```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Or specific domains
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

#### 3. Port Mapping
- **Backend**: Internal port 8001 (WebSocket endpoint)
- **Frontend**: Port 3000
- **WebSocket URL**: Should use the same domain as REACT_APP_BACKEND_URL

### Environment Variables

#### Backend (.env)
```bash
# Already configured - no changes needed
MONGO_URL=mongodb://localhost:27017
```

#### Frontend (.env)
```bash
# Already configured
REACT_APP_BACKEND_URL=https://secure-logout-fix.preview.emergentagent.com
```

**WebSocket URL Construction**:
- HTTP Backend → `ws://userauth-fix.preview.emergentagent.com/ws/trading/{id}`
- HTTPS Backend → `wss://userauth-fix.preview.emergentagent.com/ws/trading/{id}`

## Nginx/Proxy Configuration (If Needed)

If using Nginx or reverse proxy, add WebSocket upgrade headers:

```nginx
location /ws/trading/ {
    proxy_pass http://localhost:8001;
    proxy_http_version 1.1;
    proxy_set_header Upgrade $http_upgrade;
    proxy_set_header Connection "upgrade";
    proxy_set_header Host $host;
    proxy_set_header X-Real-IP $remote_addr;
    proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    proxy_set_header X-Forwarded-Proto $scheme;
    
    # WebSocket timeout settings
    proxy_read_timeout 3600s;
    proxy_send_timeout 3600s;
    proxy_connect_timeout 60s;
}
```

## Testing WebSocket Connection

### 1. Local Testing
```bash
# Start backend
cd /app/backend
uvicorn server:app --host 0.0.0.0 --port 8001

# Test WebSocket connection
wscat -c ws://localhost:8001/ws/trading/test-property-id
```

### 2. Browser Testing
Open browser console on PropertyTradingInterface page:
```javascript
// Check WebSocket connection
console.log('WebSocket state:', ws.current?.readyState);
// 0 = CONNECTING, 1 = OPEN, 2 = CLOSING, 3 = CLOSED
```

### 3. Network Tab Verification
1. Open Chrome DevTools → Network tab
2. Filter by "WS" (WebSocket)
3. Navigate to any property trading page
4. Look for: `wss://userauth-fix.preview.emergentagent.com/ws/trading/{property_id}`
5. Status should be "101 Switching Protocols"
6. Check Messages tab for real-time updates

## Common Issues and Solutions

### Issue 1: WebSocket Connection Refused
**Symptoms**: 
```
WebSocket connection to 'wss://...' failed
```

**Solutions**:
1. ✅ Verify backend is running on port 8001
2. ✅ Check REACT_APP_BACKEND_URL is correct
3. ✅ Ensure `/ws/trading/` path is proxied correctly
4. ✅ Verify WebSocket upgrade headers in proxy config
5. ✅ Check firewall/security group allows WebSocket traffic

### Issue 2: WebSocket Connects but Immediately Disconnects
**Symptoms**:
```
WebSocket connected
WebSocket disconnected, reconnecting...
```

**Solutions**:
1. ✅ Check backend logs for errors
2. ✅ Verify property_id is valid
3. ✅ Ensure ConnectionManager is working
4. ✅ Check for timeout issues in proxy

### Issue 3: CORS Errors
**Symptoms**:
```
Cross-Origin Request Blocked
```

**Solutions**:
1. ✅ Verify CORS middleware in backend
2. ✅ Add WebSocket origin to allowed origins
3. ✅ Use same domain for HTTP and WebSocket

### Issue 4: SSL/TLS Certificate Issues
**Symptoms**:
```
wss:// connection failed - certificate error
```

**Solutions**:
1. ✅ Use ws:// for local development
2. ✅ Use wss:// for production with valid SSL
3. ✅ Ensure backend domain has valid certificate

## Deployment Checklist

Before deploying with WebSocket support:

- [ ] Verify backend WebSocket endpoint is accessible
- [ ] Test WebSocket connection locally
- [ ] Configure proxy/load balancer for WebSocket upgrade
- [ ] Set appropriate timeout values (3600s recommended)
- [ ] Enable WebSocket ping/pong for keep-alive
- [ ] Test connection with production domain
- [ ] Verify fallback to polling works if WebSocket fails
- [ ] Check browser console for connection errors
- [ ] Monitor WebSocket connection count
- [ ] Set up logging for WebSocket events

## Architecture

```
┌─────────────────┐
│   Browser       │
│  (React App)    │
└────────┬────────┘
         │ wss://
         │ WebSocket
         ▼
┌─────────────────┐
│  Load Balancer  │
│  /Proxy         │
│  (Emergent)     │
└────────┬────────┘
         │ ws://
         │ Upgrade Headers
         ▼
┌─────────────────┐
│  FastAPI        │
│  Backend        │
│  Port 8001      │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ ConnectionMgr   │
│ (In-Memory)     │
└─────────────────┘
```

## Performance Considerations

### Connection Limits
- Default: Unlimited connections per property
- Consider limiting to prevent resource exhaustion
- Monitor active connections: `ws_manager.active_connections`

### Message Broadcasting
- Current: Broadcasts to all connections for a property
- Consider: Selective broadcasting based on user subscriptions
- Optimize: Use compression for large messages

### Memory Usage
- Each WebSocket connection uses ~50KB memory
- 1000 connections ≈ 50MB
- Monitor and set limits based on available resources

### Timeout Settings
- **Connection timeout**: 60 seconds (proxy)
- **Read/Write timeout**: 3600 seconds (1 hour)
- **Ping interval**: 30 seconds
- **Ping timeout**: 10 seconds

## Monitoring and Debugging

### Backend Logs
```bash
# Check WebSocket connections
tail -f /var/log/supervisor/backend.out.log | grep -i websocket

# Watch active connections
python3 -c "
from motor.motor_asyncio import AsyncIOMotorClient
# Add monitoring code
"
```

### Frontend Debugging
```javascript
// Add to PropertyTradingInterface.jsx
ws.current.addEventListener('open', () => {
  console.log('WebSocket opened');
});

ws.current.addEventListener('message', (event) => {
  console.log('WebSocket message:', event.data);
});

ws.current.addEventListener('error', (error) => {
  console.error('WebSocket error:', error);
});

ws.current.addEventListener('close', (event) => {
  console.log('WebSocket closed:', event.code, event.reason);
});
```

## Security Considerations

### Authentication
- Currently: No authentication on WebSocket connection
- Recommendation: Add token-based authentication
- Implementation: Pass JWT token in connection URL or initial message

### Rate Limiting
- Consider: Limit messages per connection
- Implement: Message throttling
- Monitor: Unusual activity patterns

### Data Validation
- Validate all incoming WebSocket messages
- Sanitize data before broadcasting
- Log suspicious activity

## Future Enhancements

1. **Authentication**: Add JWT token validation
2. **Selective Subscriptions**: Allow users to subscribe to specific updates
3. **Compression**: Enable WebSocket compression
4. **Clustering**: Support multiple backend instances with Redis pub/sub
5. **Monitoring Dashboard**: Real-time WebSocket connection metrics
6. **Auto-Reconnect**: Implement exponential backoff
7. **Message Queuing**: Buffer messages during disconnection

## Support and Resources

### Emergent Platform
- Contact support for WebSocket proxy configuration
- Request WebSocket path whitelisting: `/ws/trading/*`
- Verify timeout and connection limits

### Testing Tools
- **wscat**: Command-line WebSocket client
- **Postman**: WebSocket testing support
- **Browser DevTools**: Network tab → WS filter

### Documentation
- FastAPI WebSocket: https://fastapi.tiangolo.com/advanced/websockets/
- WebSocket RFC: https://tools.ietf.org/html/rfc6455
- MDN WebSocket API: https://developer.mozilla.org/en-US/docs/Web/API/WebSocket

---

## Summary

✅ **WebSocket endpoint**: `/ws/trading/{property_id}`
✅ **Protocol**: Automatic ws:// or wss:// based on environment
✅ **Fallback**: HTTP polling if WebSocket fails
✅ **Configuration**: Ready for Emergent platform deployment
✅ **Testing**: Browser DevTools and wscat
✅ **Security**: CORS configured, authentication recommended
✅ **Performance**: Suitable for production use

**Status**: Ready for deployment with WebSocket proxy enabled on Emergent platform.
