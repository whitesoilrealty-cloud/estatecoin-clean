# 🧪 Complete Token System Testing Guide

## System Overview
Complete real estate tokenization platform with:
- 4 token categories
- Fractionalization model
- Direct purchase
- PDF certificates
- P2P marketplace

---

## 🎯 Phase 1: Token Purchase System

### Test 1: Browse Properties
**URL:** `/properties`
**Expected:**
- ✅ 4 properties displayed
- ✅ Each has category badge (Blue/Green/Orange/Purple)
- ✅ Fractionalization info shown
- ✅ "Buy Now" and "View Details" buttons

### Test 2: Buy Tokens
**Steps:**
1. Login as user (email: whitesoilrealty@gmail.com)
2. Ensure you have balance (use Add Funds if needed)
3. Click "Buy Now" on any property
4. Modal opens with:
   - Property details
   - Balance check
   - Quantity input
   - Fractionalization info
   - Total cost calculation
5. Enter quantity (e.g., 100 tokens)
6. Accept terms
7. Click "Buy Tokens"

**Expected:**
- ✅ Success message
- ✅ Balance deducted
- ✅ Fractionalization increases
- ✅ Redirect to holdings

### Test 3: View Holdings
**URL:** `/holdings`
**Expected:**
- ✅ Portfolio summary (Investment, Current Value, P/L)
- ✅ Holdings table with:
  - Property images
  - Category badges
  - Token quantity
  - Buy vs current price
  - P/L with trending arrows
  - Download Certificate button
  - Sell button

---

## 🎯 Phase 2: Certificate System

### Test 4: Generate & Download Certificate
**Steps:**
1. Go to `/holdings`
2. Find any holding
3. Click Download Certificate icon (orange)
4. Wait for generation (spinner shows)
5. PDF downloads automatically

**Expected Certificate Contents:**
- ✅ EstateCoin branding
- ✅ Your name & email
- ✅ Property name & category
- ✅ Token symbol
- ✅ Quantity & value
- ✅ QR code for verification
- ✅ Certificate ID
- ✅ Issue date

**File Location:**
- Backend: `/app/backend/certificates/certificate_CERT-*.pdf`
- Download name: `EstateCoin_Certificate_*.pdf`

### Test 5: Verify Certificate
**Steps:**
1. Scan QR code from certificate
2. Or visit: `/api/certificates/verify/{certificate_id}`

**Expected Response:**
```json
{
  "valid": true,
  "certificate_id": "CERT-...",
  "property": "Property Name",
  "quantity": 100,
  "status": "active"
}
```

---

## 🎯 Phase 3: P2P Marketplace

### Test 6: Create Sell Listing
**Steps:**
1. Go to `/holdings`
2. Click "Sell" button on any holding
3. Sell Modal opens with:
   - Property details
   - Current market price
   - Your token quantity
4. Enter quantity to sell (less than you own)
5. Enter asking price (e.g., ₹950 if market is ₹1000)
6. See discount percentage
7. See total value you'll receive
8. Click "List for Sale"

**Expected:**
- ✅ Success message
- ✅ Listing created in database
- ✅ Appears in marketplace

### Test 7: Browse Marketplace
**URL:** `/marketplace`
**Expected:**
- ✅ All open listings displayed
- ✅ Property images with category badges
- ✅ Discount percentage badges (if below market)
- ✅ Seller username
- ✅ Quantity & prices
- ✅ Total cost
- ✅ Savings calculation
- ✅ "Buy Now" button
- ✅ "Your Listing" if you're the seller

### Test 8: Buy from Marketplace
**Requirements:** Need 2 user accounts
**Steps:**
1. User A creates listing (Test 6)
2. User B goes to `/marketplace`
3. Sees User A's listing
4. Clicks "Buy Now"
5. Balance check happens
6. Purchase completes

**Expected:**
- ✅ User B: Balance deducted
- ✅ User B: Tokens added to holdings
- ✅ User A: Balance increased
- ✅ User A: Tokens deducted from holdings
- ✅ Listing status: "sold"
- ✅ Both users have transaction records

---

## 🔧 Database Verification

### Check Holdings
```bash
mongo
use test_database
db.user_tokens.find({"user_id": "YOUR_USER_ID"}).pretty()
```

### Check Certificates
```bash
db.certificates.find().pretty()
```

### Check Marketplace Listings
```bash
db.market_listings.find({"status": "open"}).pretty()
```

### Check Transactions
```bash
db.transactions.find({"user_id": "YOUR_USER_ID"}).sort({"created_at": -1}).limit(5).pretty()
```

---

## 🎬 Complete User Journey

### Journey 1: New Investor
1. Signup → `/signup`
2. Login → `/login`
3. Add Funds → `/add-funds`
4. Browse Properties → `/properties`
5. Buy Tokens → Click "Buy Now"
6. View Holdings → `/holdings`
7. Download Certificate → Click download icon
8. Check PDF certificate

### Journey 2: Selling Tokens
1. Login → `/login`
2. Go to Holdings → `/holdings`
3. Click "Sell" on a holding
4. Set price & quantity
5. Create listing
6. View in Marketplace → `/marketplace`
7. Wait for buyer

### Journey 3: P2P Buyer
1. Login → `/login`
2. Go to Marketplace → `/marketplace`
3. Browse listings
4. Find good deal (discount shown)
5. Click "Buy Now"
6. Tokens transfer
7. Check Holdings → `/holdings`

---

## 🧪 API Testing

### Buy Tokens
```bash
curl -X POST "http://localhost:8001/api/tokens/pre-leased-commercial-1/buy" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"quantity": 100}'
```

### Get Holdings
```bash
curl "http://localhost:8001/api/user/holdings" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

### Generate Certificate
```bash
curl -X POST "http://localhost:8001/api/user/holdings/HOLDING_ID/generate-certificate" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

### Create Marketplace Listing
```bash
curl -X POST "http://localhost:8001/api/market-listings/create" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "holding_id": "HOLDING_ID",
    "quantity": 50,
    "asking_price": 950
  }'
```

### Get Marketplace Listings
```bash
curl "http://localhost:8001/api/market-listings"
```

### Buy from Listing
```bash
curl -X POST "http://localhost:8001/api/market-listings/LISTING_ID/buy" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

---

## ✅ Success Criteria

### Phase 1: Token Purchase
- [ ] Can browse properties with fractionalization info
- [ ] Can buy tokens with balance deduction
- [ ] Holdings page shows correct data
- [ ] P/L calculations are accurate
- [ ] Fractionalization increases after purchase

### Phase 2: Certificates
- [ ] Certificate generates on first download
- [ ] PDF downloads successfully
- [ ] Certificate contains all required info
- [ ] QR code is scannable
- [ ] Verification works

### Phase 3: P2P Marketplace
- [ ] Can create sell listing
- [ ] Listing appears in marketplace
- [ ] Discount percentage calculated correctly
- [ ] Can buy from listing
- [ ] Tokens & payment transfer correctly
- [ ] Both parties' holdings update

---

## 🐛 Common Issues & Solutions

### Issue: Certificate download fails
**Solution:**
- Check `/app/backend/certificates/` exists
- Check file permissions
- Check backend logs

### Issue: Marketplace listing not appearing
**Solution:**
- Check listing status is "open"
- Refresh marketplace page
- Check database: `db.market_listings.find({"status": "open"})`

### Issue: P2P buy fails
**Solution:**
- Check buyer has sufficient balance
- Check seller still owns tokens
- Check listing still open
- Check backend logs

### Issue: Holdings not updating
**Solution:**
- Refresh page
- Check database directly
- Check transaction was successful
- Check backend logs

---

## 📊 Performance Metrics

### Page Load Times
- Properties: < 2s
- Holdings: < 2s
- Marketplace: < 2s

### API Response Times
- Buy tokens: < 1s
- Generate certificate: < 3s
- Create listing: < 500ms
- P2P transfer: < 2s

---

## 🔐 Security Checks

- [ ] Cannot buy with insufficient balance
- [ ] Cannot sell more tokens than owned
- [ ] Cannot buy own listing
- [ ] Certificate IDs are unique
- [ ] Token transfers are atomic
- [ ] Balance operations are secure

---

## 📝 Test Checklist

Complete System Test:
- [ ] All 4 property categories display correctly
- [ ] Fractionalization shows and updates
- [ ] Token purchase works
- [ ] Holdings page loads with data
- [ ] P/L calculations correct
- [ ] Certificate downloads
- [ ] PDF has QR code
- [ ] Can create sell listing
- [ ] Listing appears in marketplace
- [ ] P2P buy transfer works
- [ ] No errors in console
- [ ] All balances update correctly

---

**Status: Ready for Testing**
**Last Updated:** $(date)
