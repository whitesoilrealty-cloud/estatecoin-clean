# 🌐 Domain Setup Guide - estatecoin.in & www.estatecoin.in

## 🎯 Goal
Make both `estatecoin.in` and `www.estatecoin.in` work and point to the same website.

---

## 📋 Step-by-Step Setup

### Step 1: DNS Configuration (At Your Domain Registrar)

Login to your domain registrar (GoDaddy, Namecheap, Google Domains, etc.) and add these DNS records:

#### Option A: Both Point to Same Server (Recommended)

**Record 1: Root Domain (estatecoin.in)**
```
Type: A
Name: @ (or leave blank)
Value: [Your Server IP]
TTL: 3600
```

**Record 2: WWW Subdomain (www.estatecoin.in)**
```
Type: CNAME
Name: www
Value: estatecoin.in
TTL: 3600
```

#### Option B: Using Emergent Deployment URL

**Record 1: Root Domain**
```
Type: CNAME
Name: @
Value: tokenized-realty-2.preview.emergentagent.com
TTL: 3600
```

**Record 2: WWW Subdomain**
```
Type: CNAME
Name: www
Value: tokenized-realty-2.preview.emergentagent.com
TTL: 3600
```

---

### Step 2: Emergent Platform Configuration

1. **Login to Emergent Dashboard**
   - Go to your project dashboard

2. **Navigate to Deployment Settings**
   - Click on "Settings" or "Domain Configuration"

3. **Add Custom Domains**
   - Add Domain 1: `estatecoin.in`
   - Add Domain 2: `www.estatecoin.in`
   - Both will get automatic SSL certificates

4. **Verify Domains**
   - Emergent will verify DNS records
   - Wait for SSL certificate generation (5-10 minutes)

---

### Step 3: Update Environment Variables

**Frontend Configuration:**

Edit `/app/frontend/.env`:
```bash
# Use root domain as primary
REACT_APP_BACKEND_URL=https://estatecoin.in

# OR use www version as primary
# REACT_APP_BACKEND_URL=https://www.estatecoin.in
```

**Backend Configuration:**

Edit `/app/backend/.env`:
```bash
# For production, specify both domains
CORS_ORIGINS="https://estatecoin.in,https://www.estatecoin.in"

# Frontend URL for emails/referrals
FRONTEND_URL="https://estatecoin.in"
```

---

### Step 4: Configure Redirect (Optional but Recommended)

Choose one as primary and redirect the other:

#### Option A: Redirect www → non-www (Recommended)
Make `estatecoin.in` primary, redirect `www.estatecoin.in` → `estatecoin.in`

#### Option B: Redirect non-www → www
Make `www.estatecoin.in` primary, redirect `estatecoin.in` → `www.estatecoin.in`

**How to implement:**
This is typically done at the server/proxy level (handled by Emergent automatically).

---

### Step 5: Update Backend CORS Settings

If you want to restrict CORS to your specific domains (production security):

1. **Edit backend environment:**
```bash
nano /app/backend/.env
```

2. **Change CORS_ORIGINS:**
```bash
# From:
CORS_ORIGINS="*"

# To:
CORS_ORIGINS="https://estatecoin.in,https://www.estatecoin.in,https://secure-logout-fix.preview.emergentagent.com"
```

3. **Restart backend:**
```bash
sudo supervisorctl restart backend
```

---

### Step 6: Test Both Domains

After DNS propagation (usually 15 minutes to 48 hours):

**Test Root Domain:**
```bash
curl -I https://estatecoin.in
# Should return: 200 OK
```

**Test WWW Domain:**
```bash
curl -I https://www.estatecoin.in
# Should return: 200 OK or 301/302 (redirect)
```

**Test in Browser:**
- Visit: https://estatecoin.in ✅
- Visit: https://www.estatecoin.in ✅
- Both should work!

---

## 🔍 DNS Record Examples by Registrar

### GoDaddy
```
Type: A, Name: @, Value: [IP], TTL: 600
Type: CNAME, Name: www, Value: @, TTL: 600
```

### Namecheap
```
Type: A Record, Host: @, Value: [IP], TTL: Automatic
Type: CNAME Record, Host: www, Value: estatecoin.in, TTL: Automatic
```

### Google Domains
```
Type: A, Name: @, IPv4: [IP], TTL: 1h
Type: CNAME, Name: www, Data: estatecoin.in, TTL: 1h
```

### Cloudflare
```
Type: A, Name: @, Content: [IP], Proxy: ON (orange cloud)
Type: CNAME, Name: www, Target: @, Proxy: ON (orange cloud)
```

---

## 🎯 Recommended Configuration

**Best Practice Setup:**

1. **Primary Domain:** `estatecoin.in` (without www)
2. **Secondary Domain:** `www.estatecoin.in` (redirects to primary)
3. **Why?** Cleaner, shorter URLs, better for branding

**DNS Records:**
```
A Record:     @    →  [Server IP]
CNAME Record: www  →  estatecoin.in
```

**Environment Variables:**
```bash
# Frontend
REACT_APP_BACKEND_URL=https://estatecoin.in

# Backend
CORS_ORIGINS="https://estatecoin.in,https://www.estatecoin.in"
FRONTEND_URL="https://estatecoin.in"
```

---

## 🔐 SSL Certificate Setup

**Automatic (via Emergent):**
- Emergent automatically generates SSL for both domains
- No manual intervention needed
- Certificates auto-renew

**Manual (if needed):**
```bash
# Using Let's Encrypt Certbot
sudo certbot --nginx -d estatecoin.in -d www.estatecoin.in
```

---

## ⚠️ Common Issues & Solutions

### Issue 1: DNS Not Propagating
**Symptoms:** Domain not resolving after 24 hours

**Solution:**
```bash
# Check DNS propagation
nslookup estatecoin.in
nslookup www.estatecoin.in

# Flush local DNS cache
# Windows: ipconfig /flushdns
# Mac: sudo killall -HUP mDNSResponder
# Linux: sudo systemd-resolve --flush-caches
```

### Issue 2: SSL Certificate Error
**Symptoms:** "Not Secure" warning in browser

**Solution:**
- Wait 10-15 minutes for certificate generation
- Verify both domains are added in Emergent dashboard
- Check Emergent logs for certificate errors

### Issue 3: CORS Error
**Symptoms:** API calls fail from www subdomain

**Solution:**
Update CORS in backend `.env`:
```bash
CORS_ORIGINS="https://estatecoin.in,https://www.estatecoin.in"
```
Restart backend:
```bash
sudo supervisorctl restart backend
```

### Issue 4: Redirect Loop
**Symptoms:** Page keeps redirecting

**Solution:**
- Choose ONE primary domain
- Configure redirect at DNS/proxy level
- Don't redirect both ways!

### Issue 5: Mixed Content Warning
**Symptoms:** HTTPS page loading HTTP resources

**Solution:**
Ensure all resources use HTTPS:
```javascript
// In frontend code
const API_URL = process.env.REACT_APP_BACKEND_URL; // Always use env var
```

---

## ✅ Verification Checklist

After setup, verify:

- [ ] `https://estatecoin.in` loads correctly
- [ ] `https://www.estatecoin.in` loads correctly
- [ ] Both have valid SSL certificates (green padlock)
- [ ] API calls work from both domains
- [ ] Login/signup work on both
- [ ] No CORS errors in browser console
- [ ] Images and assets load properly
- [ ] Referral links use correct domain
- [ ] Email links use correct domain

---

## 📞 DNS Propagation Check

Use these tools to check if DNS is propagated globally:

1. **DNS Checker:** https://dnschecker.org
   - Enter: estatecoin.in
   - Enter: www.estatecoin.in
   - Check A and CNAME records

2. **What's My DNS:** https://www.whatsmydns.net
   - Check global DNS propagation

3. **Command Line:**
```bash
# Check from different DNS servers
dig @8.8.8.8 estatecoin.in
dig @1.1.1.1 www.estatecoin.in
```

---

## 🚀 Quick Commands

**Update and Restart:**
```bash
# Edit backend env
nano /app/backend/.env

# Edit frontend env
nano /app/frontend/.env

# Restart services
sudo supervisorctl restart backend
sudo supervisorctl restart frontend

# Or restart all
sudo supervisorctl restart all
```

**Check Status:**
```bash
# Check if services are running
sudo supervisorctl status

# Check backend logs
tail -f /var/log/supervisor/backend.out.log

# Check frontend logs
tail -f /var/log/supervisor/frontend.out.log
```

**Test Domains:**
```bash
# Test root domain
curl -I https://estatecoin.in

# Test www domain
curl -I https://www.estatecoin.in

# Test API endpoint
curl https://estatecoin.in/api/health
curl https://www.estatecoin.in/api/health
```

---

## 📝 Summary

**What You Need to Do:**

1. **Add 2 DNS Records** at your domain registrar
   - A Record for `@` (estatecoin.in)
   - CNAME Record for `www` → estatecoin.in

2. **Configure Emergent** (if using Emergent hosting)
   - Add both domains in dashboard
   - Wait for SSL certificates

3. **Update Environment Files**
   - Frontend: `REACT_APP_BACKEND_URL=https://estatecoin.in`
   - Backend: `CORS_ORIGINS="https://estatecoin.in,https://www.estatecoin.in"`

4. **Restart Services**
   - `sudo supervisorctl restart all`

5. **Test Both URLs**
   - https://estatecoin.in ✅
   - https://www.estatecoin.in ✅

**Done! Both domains will work perfectly! 🎉**
