# How to Update Your Bank Account Details

## Step 1: Edit Bank Details File

Open this file:
```
/app/backend/config/bank_details.json
```

## Step 2: Replace with Your Details

```json
{
  "accountHolderName": "YOUR COMPANY/PERSONAL NAME",
  "accountNumber": "YOUR ACCOUNT NUMBER",
  "ifscCode": "YOUR IFSC CODE",
  "bankName": "YOUR BANK NAME (e.g., HDFC Bank, ICICI Bank)",
  "branchName": "YOUR BRANCH NAME",
  "upiId": "yourupiid@okaxis",
  "instructions": [
    "Transfer the exact amount shown above",
    "Use the reference number provided",
    "Upload payment screenshot for faster verification",
    "Funds will be credited within 5-10 minutes after verification"
  ]
}
```

## Step 3: Restart Backend

After updating, restart the backend:
```bash
sudo supervisorctl restart backend
```

## Example Bank Details

```json
{
  "accountHolderName": "EstateCoin Private Limited",
  "accountNumber": "123456789012",
  "ifscCode": "HDFC0001234",
  "bankName": "HDFC Bank",
  "branchName": "Mumbai Main Branch",
  "upiId": "estatecoin@hdfcbank",
  "instructions": [
    "Transfer the exact amount shown above",
    "Use the reference number provided",
    "Upload payment screenshot for faster verification",
    "Funds will be credited within 5-10 minutes after verification"
  ]
}
```

## Where to Find Your Details

1. **Account Number & IFSC**: Check your bank passbook or mobile app
2. **UPI ID**: Your UPI apps (PhonePe, Google Pay, Paytm)
3. **Bank & Branch Name**: On your cheque book or bank statement

## Testing

After updating, you can verify by visiting:
- Frontend: http://localhost:3000/add-funds
- API: http://localhost:8001/api/payment/bank-details

## Important Notes

- Customers will see these exact details when adding funds
- Make sure all information is correct
- Double-check account number and IFSC code
- You can update instructions as per your preference
