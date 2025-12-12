# 📊 How to Update Platform Numbers - Complete Guide

## 🎯 Overview
You now have COMPLETE CONTROL over all numbers displayed on the EstateCoin platform! Update everything from ONE centralized location.

---

## 📁 The Control Center

**File Location:** `/app/frontend/src/config/platformNumbers.js`

This single file controls:
- ✅ Homepage Total NAV
- ✅ Homepage Average Returns
- ✅ All Property Token Prices
- ✅ All Property Total Tokens
- ✅ All Property Values (NAV)
- ✅ Annual Returns/Growth Rates
- ✅ Rental Income
- ✅ Occupancy Rates
- ✅ Bank Details

---

## 🚀 Quick Update Guide

### Method 1: Direct File Edit (Fastest)

1. **Open the config file:**
   ```bash
   nano /app/frontend/src/config/platformNumbers.js
   ```

2. **Find what you want to change** (examples below)

3. **Save the file** (Ctrl+X, then Y, then Enter)

4. **Restart frontend:**
   ```bash
   sudo supervisorctl restart frontend
   ```

5. **Done!** Changes appear everywhere instantly.

---

## 📝 Common Updates (Copy-Paste Examples)

### Example 1: Fix Homepage Total NAV (Currently shows 2.5 Cr, should be 24.5 Cr)

**Find this line:**
```javascript
totalNAV: "2.50", // in Crores
```

**Change to:**
```javascript
totalNAV: "24.50", // in Crores
```

---

### Example 2: Change Property 1 Token Price

**Find:**
```javascript
property1: {
  tokenPrice: 950,
```

**Change to (e.g., increase to 1200):**
```javascript
property1: {
  tokenPrice: 1200,
```

**IMPORTANT:** When changing token price, also update totalValue to match:
```
Token Price × Total Tokens = Total Value (in rupees)
Example: 1200 × 100,000 = 120,000,000 = 12.0 Cr
```

---

### Example 3: Change Total Tokens Available

**Find:**
```javascript
totalTokens: 100000,
```

**Change to:**
```javascript
totalTokens: 150000,
```

**Remember to update totalValue accordingly:**
```
Token Price × New Total Tokens = New Total Value
950 × 150,000 = 142,500,000 = 14.25 Cr
```

---

### Example 4: Update Annual Returns

**Find:**
```javascript
annualReturn: 6,
```

**Change to:**
```javascript
annualReturn: 8.5,
```

---

### Example 5: Update Property NAV

**Find:**
```javascript
nav: 9.50,
totalValue: 9.50,
```

**Change both to:**
```javascript
nav: 12.00,
totalValue: 12.00,
```

---

## 🧮 Important Calculation Rules

### Rule 1: Token Price Formula
```
Token Price (₹) × Total Tokens = Total Value (₹)

Example:
950 × 100,000 = 95,000,000 = 9.5 Cr ✅ CORRECT
```

### Rule 2: NAV = Total Value
```
NAV should always match Total Value
Both should be in Crores

Example:
nav: 9.50
totalValue: 9.50  ✅ CORRECT
```

### Rule 3: Auto-Calculate Total NAV
```
Homepage Total NAV = Sum of all property values

Property 1: 9.50 Cr
Property 2: 5.00 Cr
Property 3: 10.00 Cr
Total NAV: 24.50 Cr ✅
```

---

## 🎯 Method 2: Use Admin UI (Visual Interface)

### Step 1: Login as Admin
- Email: `whitesoilrealty@gmail.com`
- Password: `5841741123Aa@`

### Step 2: Navigate to Admin Panel
- Click your name in header
- Click "Platform Numbers" in Admin Panel section

### Step 3: Update Numbers
- See all numbers in one page
- Edit any field
- Click "Auto-calculate from properties" for Total NAV
- Validation checks show if numbers match

### Step 4: Copy to Config File
- Page shows you which values are incorrect
- After planning, manually update the config file
- Restart frontend

---

## 📊 All Available Fields

### Homepage Section
```javascript
homepage: {
  totalNAV: "24.50",          // Homepage hero section
  totalProperties: 3,
  totalInvestors: 150,
  averageReturns: "8.5"       // Average annual returns
}
```

### Property Section (Example for Property 1)
```javascript
property1: {
  id: "prop-001",              // Don't change this
  tokenPrice: 950,             // ₹ per token
  totalTokens: 100000,         // Total tokens available
  totalValue: 9.50,            // in Crores
  nav: 9.50,                   // Net Asset Value in Crores
  annualReturn: 6,             // Annual return %
  rentalIncome: 570000,        // Yearly rental in ₹
  occupancy: 80,               // Occupancy %
  units: 45                    // Number of units
}
```

### Bank Details
```javascript
bankDetails: {
  accountName: "White Soil Advisors LLP",
  accountNumber: "50200056104649",
  ifscCode: "HDFC0000002",
  bankName: "HDFC Bank",
  branch: "Fort Branch",
  upiId: "7039839415@hdfcbank"
}
```

---

## ✅ Validation Checklist

Before saving changes, verify:

- [ ] Token Price × Total Tokens = Total Value (in ₹)
- [ ] NAV = Total Value
- [ ] Homepage Total NAV = Sum of all property values
- [ ] Annual Return % is realistic (4-25%)
- [ ] Occupancy % is between 0-100%
- [ ] All numbers are positive
- [ ] Rental Income makes sense with property value

---

## 🔧 Troubleshooting

### Issue 1: Numbers Not Updating
**Solution:**
```bash
# Clear browser cache (Ctrl+Shift+R) or
# Hard restart frontend
sudo supervisorctl stop frontend
sudo supervisorctl start frontend
```

### Issue 2: Calculation Mismatch Error
**Solution:**
Check formula: `Token Price × Total Tokens = Total Value × 10,000,000`

Example:
- Token Price: 950
- Total Tokens: 100,000
- Calculation: 950 × 100,000 = 95,000,000
- Total Value: 95,000,000 / 10,000,000 = 9.50 Cr ✅

### Issue 3: Homepage Shows Old NAV
**Solution:**
1. Update `homepage.totalNAV` in config file
2. OR use "Auto-calculate from properties" button in admin UI
3. Restart frontend

---

## 📱 What Gets Updated Automatically?

When you change numbers in the config file, these pages update:

### Home Page
- Hero section Total NAV ✅
- Hero section Average Returns ✅
- Stats cards ✅

### Properties Page
- Token prices ✅
- Available tokens ✅
- Annual returns ✅
- NAV display ✅

### Property Detail Page
- Live price ticker ✅
- Token price ✅
- Total value ✅
- NAV ✅
- Returns ✅

### Add Funds Page
- Bank account details ✅
- UPI ID ✅

---

## 🎨 Advanced: Add New Properties

To add a 4th property:

1. Add to config file:
```javascript
property4: {
  id: "prop-004",
  tokenPrice: 750,
  totalTokens: 120000,
  totalValue: 9.00,
  nav: 9.00,
  annualReturn: 7,
  rentalIncome: 630000,
  occupancy: 90,
  units: 30
}
```

2. Update `homepage.totalProperties: 4`

3. Add property to database via admin panel

---

## 📞 Support

### Need Help?
- **Config File:** `/app/frontend/src/config/platformNumbers.js`
- **Admin UI:** `/admin/numbers-config` (after login)
- **Restart Command:** `sudo supervisorctl restart frontend`

### Quick Commands
```bash
# View config file
cat /app/frontend/src/config/platformNumbers.js

# Edit config file
nano /app/frontend/src/config/platformNumbers.js

# Restart to apply changes
sudo supervisorctl restart frontend

# Check if frontend is running
sudo supervisorctl status frontend
```

---

## ✨ Summary

**You Now Have:**
- ✅ One file to control all numbers
- ✅ Admin UI to plan changes visually
- ✅ Auto-validation to prevent mistakes
- ✅ Instant updates across entire platform
- ✅ Easy calculation helpers

**No More:**
- ❌ Editing multiple files
- ❌ Mismatched numbers
- ❌ Confusing calculations
- ❌ Manual updates on every page

**Your numbers, your control! 🎯**
