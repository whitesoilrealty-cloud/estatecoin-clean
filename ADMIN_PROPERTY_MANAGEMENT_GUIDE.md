# Admin Property Management Guide

## Overview
Complete guide to managing properties on the EstateCoin platform through the admin interface.

## Accessing Property Management

**URL:** `https://your-domain.com/admin/properties`

## Features

### 1. View All Properties
- See all properties in a card-based layout
- Each property shows:
  - Property image
  - Name and location
  - Status badge (active/funded/inactive)
  - Type badge (Commercial/Residential, etc.)
  - Total value
  - Token price
  - Available tokens / Total tokens
  - Annual return percentage

### 2. Edit Property

Click the **Edit** button on any property to modify:

#### Basic Information
- **Property Name**: e.g., "Pre-Leased Commercial Office"
- **Location**: e.g., "Mumbai, Maharashtra"
- **Type**: Select from dropdown
  - Commercial
  - Residential
  - Pre-Leased Commercial
  - Pre-Leased Residential
  - Under Construction Commercial
  - Under Construction Residential
- **Status**: 
  - `active`: Available for investment
  - `funded`: Fully funded (no more tokens available)
  - `inactive`: Not visible to users

#### Financial Details
- **Total Value (₹)**: Total property value
- **Token Price (₹)**: Price per token
- **Total Tokens**: Total number of tokens
- **Available Tokens**: Tokens still available for purchase
- **Annual Return (%)**: Expected annual return percentage

#### Property Details
- **Image URL**: URL to property image
- **Address**: Full property address
- **City**: City name
- **State**: State name
- **Property Size**: e.g., "5000 sq ft"
- **Occupancy Rate (%)**: Current occupancy percentage
- **Description**: Detailed property description

### 3. Add New Property

Click **Add Property** button to create a new property.

#### Required Fields (marked with *)
- Property Name
- Location
- Type
- Status
- Total Value
- Token Price
- Total Tokens
- Available Tokens
- Annual Return
- Image URL

#### Optional Fields
- Address, City, State
- Property Size
- Occupancy Rate
- Description

### 4. Delete Property

Click **Delete** button to remove a property.

**Important:** 
- Cannot delete properties with active investments
- Deletion is permanent and cannot be undone
- Confirmation dialog will appear before deletion

## Best Practices

### Setting Token Allocation
```
Total Tokens = Total Value / Token Price

Example:
Total Value: ₹25,00,000
Token Price: ₹1,000
Total Tokens: 25,000
```

### Initial Setup
When adding a new property:
- Set `Available Tokens = Total Tokens` initially
- Set `Status = active` to make it visible
- Use high-quality images (recommended: 1200x800px)

### Managing Active Properties
- Update `Available Tokens` manually as purchases happen, or let the system handle it automatically
- Change `Status` to `funded` when all tokens are sold
- Set `Status` to `inactive` to temporarily hide property

### Image URLs
Recommended sources for property images:
- Unsplash: https://unsplash.com/s/photos/real-estate
- Upload to your CDN/server
- Use existing property images

Format: `https://images.unsplash.com/photo-xxxxx?w=1200`

## Property Status Flow

```
active → funded (when availableTokens = 0)
active → inactive (to hide from users)
inactive → active (to re-enable)
```

## API Endpoints Used

### Get All Properties
```
GET /api/properties
```

### Update Property
```
PUT /api/properties/{property_id}
```

### Delete Property
```
DELETE /api/properties/{property_id}
```

### Create Property
```
POST /api/properties
```

## Common Tasks

### Change Property Price
1. Click **Edit** on the property
2. Update **Token Price**
3. Optionally update **Total Tokens** if needed
4. Click **Save**

### Mark Property as Sold Out
1. Click **Edit** on the property
2. Set **Available Tokens** to `0`
3. Set **Status** to `funded`
4. Click **Save**

### Hide Property Temporarily
1. Click **Edit** on the property
2. Set **Status** to `inactive`
3. Click **Save**
4. Property won't be visible on Properties page

### Update Property Image
1. Upload new image to image hosting service
2. Copy image URL
3. Click **Edit** on the property
4. Update **Image URL** field
5. Click **Save**

### Bulk Operations
For bulk updates, you can:
1. Use MongoDB directly
2. Use the add_property.py script
3. Use API with a custom script

## Troubleshooting

### Cannot Delete Property
**Error:** "Cannot delete property with X active investments"

**Solution:** Properties with active investments cannot be deleted to maintain data integrity. Instead:
- Set status to `inactive` to hide it
- Wait until all investments are completed/sold
- Then delete

### Image Not Displaying
**Possible causes:**
- Invalid image URL
- HTTPS mixed content (HTTP image on HTTPS site)
- Image host blocking referrers

**Solution:**
- Use HTTPS image URLs
- Test URL in browser first
- Consider uploading to your own server

### Property Not Showing on Website
**Check:**
1. Status is set to `active`
2. Available tokens > 0
3. Refresh the properties page
4. Check browser cache

## Security Notes

### Access Control
Currently, the admin properties page is accessible to all users. For production:
1. Add admin authentication
2. Restrict access to admin users only
3. Add audit logging for property changes

### Recommended Protection
```javascript
// In App.js, protect the route:
<Route path="/admin/properties" element={
  <ProtectedRoute requireAdmin={true}>
    <AdminProperties />
  </ProtectedRoute>
} />
```

## Future Enhancements

Planned features:
- [ ] Bulk import from CSV/Excel
- [ ] Image upload directly from admin panel
- [ ] Property analytics dashboard
- [ ] Investment tracking per property
- [ ] Automated status updates
- [ ] Property performance reports
- [ ] Clone property feature
- [ ] Property templates

## Support

For technical issues:
- Check browser console for errors
- Verify backend is running
- Check network tab for API failures
- Review `/var/log/supervisor/backend.err.log`

## Quick Reference

| Action | Button | Location |
|--------|--------|----------|
| View All | - | /admin/properties |
| Add New | + Add Property | Top right |
| Edit | Edit | On each property card |
| Delete | Delete | On each property card |
| Refresh | Refresh | Top right |

## Example Property Data

```json
{
  "name": "Luxury Commercial Office",
  "location": "Mumbai, Maharashtra",
  "type": "Pre-Leased Commercial",
  "image": "https://images.unsplash.com/photo-1486406146926-c627a92ad1ab?w=1200",
  "totalValue": 25000000,
  "tokenPrice": 1000,
  "totalTokens": 25000,
  "availableTokens": 25000,
  "annualReturn": 8.0,
  "status": "active",
  "details": {
    "address": "BKC, Bandra East",
    "city": "Mumbai",
    "state": "Maharashtra",
    "zipCode": "400051",
    "builtYear": 2020,
    "propertySize": "50000 sq ft",
    "occupancyRate": 95.0,
    "description": "Prime commercial office space in BKC"
  }
}
```
