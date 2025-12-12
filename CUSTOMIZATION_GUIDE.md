# EstateCoin Platform Customization Guide

## 1. Change Theme Colors (Light Orange to Your Color)

### File: `/app/frontend/src/index.css`

**Current Orange Theme:**
```css
--primary: 0 0% 9%;
```

**Change to Your Colors:**
Find and replace all instances of orange colors:

**For Blue Theme:**
- Replace `orange-50` with `blue-50`
- Replace `orange-100` with `blue-100`
- Replace `orange-500` with `blue-500`
- Replace `orange-600` with `blue-600`

**For Custom Color (e.g., Purple):**
```css
/* In index.css, modify these values */
--primary: 270 95% 75%;        /* Purple */
--primary-foreground: 0 0% 98%;
```

**Quick Find & Replace:**
```bash
# In /app/frontend/src directory
# Replace orange with your color (e.g., blue, green, purple)
grep -rl "orange-" . | xargs sed -i 's/orange-/blue-/g'
```

---

## 2. Change Website Text & Content

### Home Page Text

**File: `/app/frontend/src/pages/Home.jsx`**

**Change Main Heading:**
```jsx
Line 19: <h1 className="text-5xl md:text-6xl font-bold text-gray-900 mb-6">
  Invest in Real Estate
  <span className="block text-orange-500 mt-2">Through Tokenization</span>
</h1>
```

**Change Description:**
```jsx
Line 23: <p className="text-xl text-gray-600 mb-8 max-w-3xl mx-auto">
  Democratizing real estate investment through blockchain technology.
  Own fractional shares of premium properties with as little as $100.
</p>
```

**Change Stats:**
```jsx
Lines 36-50: 
<div className="text-4xl font-bold text-orange-500 mb-2">$50M+</div>
<div className="text-gray-600">Total Property Value</div>
```

### Change Brand Name (EstateCoin to Your Name)

**Files to Edit:**
1. `/app/frontend/src/components/Header.jsx` - Line 11
2. `/app/frontend/src/pages/Home.jsx` - Line 63
3. `/app/frontend/src/pages/Login.jsx` - Line 36
4. `/app/backend/server.py` - Line 428

**Example:**
```jsx
// Change from
<span className="text-xl font-bold text-gray-900">EstateCoin</span>

// To
<span className="text-xl font-bold text-gray-900">YourBrandName</span>
```

---

## 3. Add/Edit Properties

### Method 1: Through Database (Recommended)

**Edit File: `/app/backend/seed_db.py`**

**Add New Property:**
```python
# Around line 14, add your property to properties_data array:
{
    "id": "5",  # Unique ID
    "name": "Your Property Name",
    "location": "City, State",
    "type": "Residential",  # or Commercial, Hospitality
    "image": "https://your-image-url.com/image.jpg",
    "totalValue": 10000000,
    "tokenPrice": 200,
    "totalTokens": 50000,
    "availableTokens": 50000,
    "annualReturn": 9.5,
    "status": "active",
    "details": {
        "address": "Full address here",
        "yearBuilt": 2022,
        "units": 30,
        "occupancy": 95,
        "rentalIncome": 950000,
        "description": "Your property description here..."
    },
    "documents": [
        {"name": "Property Valuation Report", "type": "PDF", "verified": True},
        {"name": "Legal Documentation", "type": "PDF", "verified": True}
    ],
    "createdAt": datetime.utcnow(),
    "updatedAt": datetime.utcnow()
}
```

**Then run:**
```bash
cd /app/backend
python seed_db.py
```

### Method 2: Through API

**Use this curl command:**
```bash
curl -X POST http://localhost:8001/api/properties \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Your Property Name",
    "location": "Mumbai, India",
    "type": "Residential",
    "image": "https://images.unsplash.com/photo-xyz",
    "totalValue": 5000000,
    "tokenPrice": 100,
    "totalTokens": 50000,
    "availableTokens": 50000,
    "annualReturn": 8.5,
    "status": "active",
    "details": {
      "address": "123 Main Street",
      "yearBuilt": 2020,
      "units": 45,
      "occupancy": 95,
      "rentalIncome": 425000,
      "description": "Premium property..."
    },
    "documents": [
      {"name": "Valuation Report", "type": "PDF", "verified": true}
    ]
  }'
```

---

## 4. Property Images

### Option 1: Use Free Image URLs

**Free Image Sources:**
1. **Unsplash:** https://unsplash.com/s/photos/real-estate
2. **Pexels:** https://www.pexels.com/search/property/
3. **Pixabay:** https://pixabay.com/images/search/building/

**Get Image URL:**
- Right-click on image → "Copy image address"
- Use that URL in the "image" field

**Example URLs:**
```
https://images.unsplash.com/photo-1560518883-ce09059eeffa?w=800
https://images.pexels.com/photos/1396122/pexels-photo-1396122.jpeg?w=800
```

### Option 2: Upload Your Own Images

**Use Free Image Hosting:**
1. **Imgur:** https://imgur.com
   - Upload image → Get direct link
   - Use link ending with `.jpg` or `.png`

2. **ImgBB:** https://imgbb.com
   - Upload → Copy "Direct link"

---

## 5. Edit Property Descriptions

**File: `/app/backend/seed_db.py`**

**Change Description:**
```python
"description": "Write your custom property description here. Include key features, amenities, location benefits, and investment highlights."
```

**Make it Compelling:**
- Highlight unique features
- Mention location advantages
- Include amenities
- Add investment benefits

**Example:**
```python
"description": "Luxurious 3BHK apartments in prime location near Metro station. Features include clubhouse, swimming pool, gym, and 24/7 security. Expected rental yield of 8.5% with high appreciation potential in rapidly developing area."
```

---

## 6. Change Currency (₹ to $ or other)

### Change Rupee Symbol to Dollar

**Files to Edit:**

1. **Header Balance Display**
   `/app/frontend/src/components/Header.jsx` - Line 66
   ```jsx
   <span className="text-sm font-medium">₹{user.balance.toLocaleString()}</span>
   // Change to
   <span className="text-sm font-medium">${user.balance.toLocaleString()}</span>
   ```

2. **Add Funds Page**
   `/app/frontend/src/pages/AddFunds.jsx`
   - Find all `₹` and replace with `$`

3. **Admin Deposits**
   `/app/frontend/src/pages/AdminDeposits.jsx`
   - Find all `₹` and replace with `$`

---

## 7. Customize Starting Balance

**File: `/app/backend/models/user.py`**

```python
Line 11: balance: float = 100000.0  # Starting balance

# Change to your desired amount
balance: float = 500000.0  # Now users start with ₹5,00,000
```

---

## 8. Edit Instructions & Help Text

### Bank Transfer Instructions

**File: `/app/backend/config/bank_details.json`**

```json
"instructions": [
  "Your custom instruction 1",
  "Your custom instruction 2",
  "Your custom instruction 3"
]
```

### Property Investment Instructions

**File: `/app/frontend/src/pages/PropertyDetail.jsx`**

Around line 300+, find and edit compliance texts.

---

## 9. Change Logo

### Option 1: Replace Icon

**File: `/app/frontend/src/components/Header.jsx`**

```jsx
Line 10: <Building2 className="h-8 w-8 text-orange-500" />

// Replace with your icon or image
<img src="/path/to/your-logo.png" alt="Logo" className="h-8 w-8" />
```

### Option 2: Add Custom Logo Image

1. Put your logo in `/app/frontend/public/logo.png`
2. Update Header.jsx:
```jsx
<img src="/logo.png" alt="YourBrand" className="h-8 w-8" />
```

---

## 10. Quick Theme Change Commands

### Change to Blue Theme
```bash
cd /app/frontend/src
grep -rl "orange-50" . | xargs sed -i 's/orange-50/blue-50/g'
grep -rl "orange-100" . | xargs sed -i 's/orange-100/blue-100/g'
grep -rl "orange-500" . | xargs sed -i 's/orange-500/blue-500/g'
grep -rl "orange-600" . | xargs sed -i 's/orange-600/blue-600/g'
```

### Change to Green Theme
```bash
cd /app/frontend/src
grep -rl "orange-" . | xargs sed -i 's/orange-/green-/g'
```

---

## 11. After Making Changes

**Always run:**
```bash
# Frontend will auto-reload (hot reload enabled)
# If not, restart:
sudo supervisorctl restart frontend

# Backend needs restart:
sudo supervisorctl restart backend
```

---

## 12. Common Customization Files Summary

| What to Change | File Location |
|---------------|---------------|
| Theme Colors | `/app/frontend/src/index.css` |
| Brand Name | `/app/frontend/src/components/Header.jsx` |
| Home Page Text | `/app/frontend/src/pages/Home.jsx` |
| Properties | `/app/backend/seed_db.py` |
| Bank Details | `/app/backend/config/bank_details.json` |
| Starting Balance | `/app/backend/models/user.py` |
| Currency Symbol | Multiple files (search for ₹) |

---

## Need Help?

- **View file:** `cat /app/path/to/file.jsx`
- **Edit file:** Use any text editor
- **Search text:** `grep -r "text to find" /app/frontend/src`
- **Replace text:** `sed -i 's/old/new/g' /app/path/to/file.jsx`

---

**Pro Tip:** Always make a backup before major changes:
```bash
cp /app/frontend/src/pages/Home.jsx /app/frontend/src/pages/Home.jsx.backup
```
