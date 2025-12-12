# Property Token Data Loss Fix

## 🔴 Critical Issue Identified

**Problem**: Editing property details in the Admin Properties page was causing token data (totalTokens, availableTokens, soldTokens) to be cleared or reset to zero/null, effectively making properties unusable.

## 🔍 Root Cause Analysis

### Backend Issue
The property update endpoint (`PUT /api/properties/{property_id}`) was using a direct `$set` operation that would overwrite ALL fields with the incoming data, including token fields.

**Problem Code (server.py line 282-306):**
```python
# OLD CODE - UNSAFE
@api_router.put("/properties/{property_id}")
async def update_property(property_id: str, property_data: dict):
    result = await db.properties.update_one(
        {"id": property_id},
        {"$set": property_data}  # ⚠️ Overwrites everything, including empty/null values
    )
```

**What happened:**
- When admin edited a property (e.g., changed just the name)
- If token fields were empty, null, or 0 in the form
- The backend would save those empty values, overwriting valid token data
- Properties would lose their token information

### Frontend Issue
The admin form (`AdminProperties.jsx`) was sending token data without validation, allowing null/0/empty values to be submitted.

## ✅ Solutions Implemented

### 1. Backend Protection (server.py)

Added **intelligent field protection** to preserve critical token data:

```python
# NEW CODE - SAFE
@api_router.put("/properties/{property_id}")
async def update_property(property_id: str, property_data: dict):
    # Get existing property first
    existing_property = await db.properties.find_one({"id": property_id})
    
    # CRITICAL: Protect token fields from being accidentally cleared
    protected_fields = ['totalTokens', 'availableTokens', 'soldTokens']
    
    for field in protected_fields:
        # If field is missing, null, 0, or empty in update data
        if field not in property_data or property_data[field] in [None, 0, '', 'null']:
            # Preserve the existing value
            if field in existing_property:
                property_data[field] = existing_property[field]
    
    # Validate token data integrity
    if 'totalTokens' in property_data and 'soldTokens' in property_data:
        total = property_data.get('totalTokens', 0)
        sold = property_data.get('soldTokens', 0)
        available = total - sold
        property_data['availableTokens'] = max(0, available)
```

**Protection Features:**
- ✅ Prevents token fields from being set to null, 0, or empty strings
- ✅ Preserves existing token values if update data is invalid
- ✅ Automatically recalculates `availableTokens` based on `totalTokens - soldTokens`
- ✅ Logs warnings when fields are protected
- ✅ Validates token math before saving

### 2. Frontend Validation (AdminProperties.jsx)

Added **pre-submission validation** to catch errors before they reach the backend:

```javascript
const handleSave = async (propertyId) => {
  // Validate critical token fields before sending
  const totalTokens = parseInt(formData.totalTokens);
  const availableTokens = parseInt(formData.availableTokens);
  
  if (isNaN(totalTokens) || totalTokens <= 0) {
    toast.error('Total tokens must be a valid positive number');
    return;
  }
  
  if (isNaN(availableTokens) || availableTokens < 0) {
    toast.error('Available tokens must be a valid non-negative number');
    return;
  }
  
  if (availableTokens > totalTokens) {
    toast.error('Available tokens cannot exceed total tokens');
    return;
  }
  
  // ... continue with update
}
```

**Validation Features:**
- ✅ Ensures token values are valid numbers
- ✅ Prevents negative tokens
- ✅ Prevents available tokens from exceeding total tokens
- ✅ Shows clear error messages to admin
- ✅ Blocks invalid updates from being sent

### 3. Data Recovery Script

Created `restore_properties_with_tokens.py` to:
- ✅ Restore default properties if database is empty
- ✅ Check token data integrity across all properties
- ✅ Identify and report token-related issues
- ✅ Provide detailed token allocation summary

## 🚀 How to Use

### If Properties Lost Token Data:

1. **Run the recovery script:**
   ```bash
   cd /app/backend
   python3 restore_properties_with_tokens.py
   ```

2. **Restart backend:**
   ```bash
   sudo supervisorctl restart backend
   ```

3. **Verify in admin panel:**
   - Navigate to Admin Properties page
   - Check that all properties show token counts
   - Try editing a property (non-token fields)
   - Confirm tokens are preserved

### When Editing Properties:

**Safe to edit:**
- Property name
- Location
- Description
- Images
- Pricing (tokenPrice, totalValue)
- Status
- NAV values
- Any other non-token fields

**Token fields are now protected:**
- totalTokens - protected from null/0 values
- availableTokens - auto-calculated if needed
- soldTokens - protected from null/0 values

**Admin will see validation errors if:**
- Token values are empty or invalid
- Available tokens exceed total tokens
- Token values are negative

## 📊 Token Data Integrity Rules

1. **totalTokens** = Total number of tokens for the property (fixed at creation)
2. **soldTokens** = Number of tokens currently owned by investors
3. **availableTokens** = totalTokens - soldTokens (auto-calculated)

**Math validation:**
```
totalTokens >= 0
soldTokens >= 0
availableTokens >= 0
totalTokens = soldTokens + availableTokens
```

## 🔒 What's Protected Now

1. **Backend Protection Layer:**
   - Automatic preservation of token values
   - Token math validation
   - Logging of protection events
   - Error handling for invalid data

2. **Frontend Validation Layer:**
   - Pre-submission checks
   - User-friendly error messages
   - Prevents bad data from being sent
   - Clear success confirmation

3. **Data Integrity:**
   - Token calculations are automatic
   - Investment records remain consistent
   - Property-investor relationships preserved

## 🧪 Testing the Fix

### Test 1: Edit Property Name (Safe Operation)
```
1. Go to Admin Properties page
2. Click Edit on any property
3. Change only the property name
4. Save
5. Verify: Token counts should remain unchanged
```

### Test 2: Try Invalid Token Values (Should Fail)
```
1. Go to Admin Properties page
2. Click Edit on any property
3. Try to clear totalTokens field
4. Try to save
5. Expected: Validation error "Total tokens must be a valid positive number"
6. Verify: Update is blocked, tokens are preserved
```

### Test 3: Token Math Validation
```
1. Edit a property
2. Set availableTokens > totalTokens
3. Try to save
4. Expected: Validation error "Available tokens cannot exceed total tokens"
```

## 📝 Database State

**Restored Properties:**
```
Tech Park - Phase 2 Development:
  Total Tokens: 100,000
  Available: 100,000
  Sold: 0
  Price per Token: ₹1,000

Underconstruction Residential:
  Total Tokens: 100,000
  Available: 100,000
  Sold: 0
  Price per Token: ₹720
```

## 🎯 Impact

**Before Fix:**
- ❌ Editing properties could delete token data
- ❌ No validation on token values
- ❌ No protection for critical fields
- ❌ Properties could become unusable
- ❌ Investment data could be corrupted

**After Fix:**
- ✅ Token data is protected during updates
- ✅ Invalid values are rejected with clear errors
- ✅ Token math is automatically validated
- ✅ Existing values are preserved
- ✅ Admin gets immediate feedback
- ✅ Properties remain functional
- ✅ Investment integrity is maintained

## 🚨 Important Notes

1. **Token fields should rarely need editing** - They are typically set during property creation and only change through actual investments/sales

2. **If you need to change token allocation:**
   - Be very careful and deliberate
   - Ensure math is correct: total = sold + available
   - Verify no active investments are affected
   - Consider using the NAV management page instead

3. **The protection layer will:**
   - Log warnings when it prevents data loss
   - Auto-fix available tokens based on total and sold
   - Reject obviously invalid values

4. **Recovery is always possible:**
   - Run `restore_properties_with_tokens.py` if needed
   - Check investment records to calculate actual sold tokens
   - Manual database fixes are possible but use the script first

## ✅ Verification Checklist

- [x] Backend protection implemented
- [x] Frontend validation added
- [x] Recovery script created and tested
- [x] Properties restored in database
- [x] Backend restarted with fixes
- [x] Token data integrity verified
- [x] Documentation created

## 🔄 Future Improvements

Consider implementing:
1. **Audit trail** for property edits
2. **Separate admin permissions** for token field editing
3. **Token freeze option** to prevent any changes
4. **Automatic backup** before property updates
5. **Investment-based token reconciliation** on every update

---

**Status**: ✅ **FIXED AND DEPLOYED**
**Severity**: Critical (Data Loss)
**Resolution**: Backend protection + Frontend validation + Recovery tool
**Date**: November 7, 2025
