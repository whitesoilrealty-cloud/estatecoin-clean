# Backend Implementation Contracts

## Mock Data to Replace

### From mock.js:
1. **properties** - Array of property objects with details, documents, and token information
2. **userInvestments** - User's investment portfolio data
3. **revenueDistributions** - Revenue distribution history

## API Contracts

### 1. Properties API

#### GET /api/properties
- **Purpose**: Fetch all properties with optional filtering
- **Query Params**: 
  - `status` (optional): 'active' | 'funded' | 'all'
  - `type` (optional): 'residential' | 'commercial' | 'hospitality'
- **Response**: Array of property objects
```json
[{
  "id": "string",
  "name": "string",
  "location": "string",
  "type": "string",
  "image": "string",
  "totalValue": number,
  "tokenPrice": number,
  "totalTokens": number,
  "availableTokens": number,
  "annualReturn": number,
  "status": "active" | "funded",
  "details": {
    "address": "string",
    "yearBuilt": number,
    "units": number,
    "occupancy": number,
    "rentalIncome": number,
    "description": "string"
  },
  "documents": Array
}]
```

#### GET /api/properties/:id
- **Purpose**: Fetch single property details
- **Response**: Single property object

#### POST /api/properties
- **Purpose**: Create new property (admin)
- **Body**: Property object
- **Response**: Created property

### 2. Investments API

#### GET /api/investments/user/:userId
- **Purpose**: Fetch user's investment portfolio
- **Response**: Array of user investments
```json
[{
  "id": "string",
  "userId": "string",
  "propertyId": "string",
  "propertyName": "string",
  "tokensOwned": number,
  "investmentValue": number,
  "currentValue": number,
  "totalReturns": number,
  "returnRate": number,
  "purchaseDate": "date"
}]
```

#### POST /api/investments
- **Purpose**: Create new investment (purchase tokens)
- **Body**:
```json
{
  "userId": "string",
  "propertyId": "string",
  "tokenAmount": number
}
```
- **Response**: Created investment object

### 3. Revenue Distributions API

#### GET /api/distributions/user/:userId
- **Purpose**: Fetch user's revenue distribution history
- **Response**: Array of distributions
```json
[{
  "id": "string",
  "userId": "string",
  "propertyId": "string",
  "propertyName": "string",
  "amount": number,
  "date": "date",
  "status": "completed" | "pending",
  "type": "string"
}]
```

#### GET /api/distributions/property/:propertyId
- **Purpose**: Fetch all distributions for a property
- **Response**: Array of distributions

## MongoDB Models

### 1. Property Model
- Collection: `properties`
- Fields: id, name, location, type, image, totalValue, tokenPrice, totalTokens, availableTokens, annualReturn, status, details, documents, createdAt, updatedAt

### 2. Investment Model
- Collection: `investments`
- Fields: id, userId, propertyId, tokensOwned, investmentValue, purchaseDate, createdAt, updatedAt

### 3. RevenueDistribution Model
- Collection: `revenue_distributions`
- Fields: id, userId, propertyId, amount, date, status, type, createdAt, updatedAt

## Frontend Integration Plan

### Files to Update:
1. **Properties.jsx**
   - Replace `import { properties } from '../mock'` with API call to `/api/properties`
   - Add loading states and error handling

2. **PropertyDetail.jsx**
   - Replace `properties.find()` with API call to `/api/properties/:id`
   - Update invest button to POST to `/api/investments`

3. **Dashboard.jsx**
   - Replace `userInvestments` with API call to `/api/investments/user/:userId`
   - Replace `revenueDistributions` with API call to `/api/distributions/user/:userId`

### New Utilities:
- Create `/app/frontend/src/utils/api.js` for centralized API calls
- Use axios with REACT_APP_BACKEND_URL from .env

## Implementation Steps

1. Create MongoDB models in `/app/backend/models/`
2. Create API routes in `/app/backend/server.py`
3. Seed database with mock data for testing
4. Create API utility in frontend
5. Update frontend components to use API calls
6. Test integration
