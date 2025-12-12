# EstateCoin Automation System Documentation

## Overview
This document explains the automated systems for token allocation, rental income distribution, and payment verification.

## Features Implemented

### 1. Automatic Token Allocation (2-Day Processing)

**How it works:**
- When a user purchases tokens, investment is created with `status: "pending"`
- After 2 days, automation scheduler automatically:
  - Changes status to `"active"`
  - Sets `tokenAllocationDate`
  - Sends email/SMS notification to user
  - User starts receiving monthly rental income

**Manual Trigger (for testing):**
```bash
curl -X POST https://your-domain.com/api/automation/allocate-tokens
```

### 2. Monthly Rental Income Distribution (0.5%)

**How it works:**
- Runs daily to check for rental income distribution
- For each active investment:
  - Checks if today matches the token allocation day
  - Calculates 0.5% of investment value as rental income
  - Creates revenue distribution record
  - Credits amount to user's wallet
  - Sends notification to user

**Calculation:**
```
Monthly Rental = Investment Value × 0.005 (0.5%)
```

**Example:**
- Investment: ₹1,00,000
- Monthly Rental: ₹500
- Distribution Date: Same day as token allocation (e.g., 15th of every month)

**Manual Trigger (for testing):**
```bash
curl -X POST https://your-domain.com/api/automation/distribute-rental
```

### 3. Auto Bank Deposit Verification

**How it works:**
- Checks pending deposits hourly
- Verifies by matching:
  - Amount
  - Bank account number
  - User details
- Auto-credits to user wallet
- Sends confirmation notification

**Manual Trigger (for testing):**
```bash
curl -X POST https://your-domain.com/api/automation/verify-deposits
```

## Setup Instructions

### Option 1: Run as Background Process (Development)

```bash
cd /app/backend
nohup python3 automation_scheduler.py > automation.log 2>&1 &
```

### Option 2: Run as System Service (Production)

1. Copy service file:
```bash
sudo cp /app/backend/estatecoin-scheduler.service /etc/systemd/system/
```

2. Enable and start service:
```bash
sudo systemctl enable estatecoin-scheduler
sudo systemctl start estatecoin-scheduler
```

3. Check status:
```bash
sudo systemctl status estatecoin-scheduler
```

4. View logs:
```bash
sudo journalctl -u estatecoin-scheduler -f
```

### Option 3: Add to Supervisor (Current Setup)

Add to `/etc/supervisor/conf.d/automation.conf`:
```ini
[program:automation-scheduler]
command=/usr/bin/python3 /app/backend/automation_scheduler.py
directory=/app/backend
autostart=true
autorestart=true
stderr_logfile=/var/log/supervisor/automation.err.log
stdout_logfile=/var/log/supervisor/automation.out.log
```

Then:
```bash
sudo supervisorctl reread
sudo supervisorctl update
sudo supervisorctl start automation-scheduler
```

## Testing the Automation

### Create Test Investment

1. Login to the platform
2. Purchase tokens from any property
3. Investment will be created with `status: "pending"`

### Check Automation Status

```bash
curl https://your-domain.com/api/automation/status
```

Response:
```json
{
  "status": "active",
  "pendingTokenAllocations": 5,
  "activeInvestments": 12,
  "pendingDeposits": 3,
  "lastRun": "2025-10-13T20:00:00"
}
```

### Manually Trigger (for immediate testing)

Instead of waiting 2 days, trigger immediately:

```bash
# Allocate pending tokens
curl -X POST https://your-domain.com/api/automation/allocate-tokens

# Distribute rental income
curl -X POST https://your-domain.com/api/automation/distribute-rental

# Verify pending deposits
curl -X POST https://your-domain.com/api/automation/verify-deposits
```

## Database Changes

### Investment Collection
Added fields:
- `status`: "pending" | "active" | "sold"
- `tokenAllocationDate`: ISO date string

### Revenue Distribution Collection
Added fields:
- `investmentId`: Links to specific investment
- `distributionDate`: ISO date string

### Payment Collection
Added fields:
- `verifiedAt`: Timestamp
- `verificationMethod`: "auto" | "manual"

## Notification System

### Current Implementation
- Logs notifications to console/log file
- Ready for integration with:
  - Email: SendGrid, AWS SES, SMTP
  - SMS: Twilio, MSG91, AWS SNS

### To Add Email Notifications

Install email service:
```bash
pip install sendgrid
```

Update `automation_scheduler.py`:
```python
from sendgrid import SendGridAPIClient
from sendgrid.helpers.mail import Mail

async def send_allocation_notification(self, user, investment, property_data):
    message = Mail(
        from_email='noreply@estatecoin.com',
        to_emails=user.get('email'),
        subject='Tokens Allocated Successfully!',
        html_content=f'<strong>Your {investment.get("tokensOwned")} tokens have been allocated!</strong>'
    )
    
    sg = SendGridAPIClient(os.environ.get('SENDGRID_API_KEY'))
    response = sg.send(message)
```

### To Add SMS Notifications

Install SMS service:
```bash
pip install twilio
```

Update `automation_scheduler.py`:
```python
from twilio.rest import Client

async def send_sms_notification(self, phone, message):
    client = Client(
        os.environ.get('TWILIO_ACCOUNT_SID'),
        os.environ.get('TWILIO_AUTH_TOKEN')
    )
    
    client.messages.create(
        body=message,
        from_=os.environ.get('TWILIO_PHONE_NUMBER'),
        to=phone
    )
```

## Monitoring

### Check Scheduler Logs

```bash
tail -f /var/log/supervisor/automation.out.log
```

### Monitor Database

```python
# Check pending investments
db.investments.find({"status": "pending"}).count()

# Check this month's distributions
db.revenue_distributions.find({
    "distributionDate": {
        "$gte": "2025-10-01T00:00:00"
    }
}).count()
```

## Troubleshooting

### Scheduler Not Running

1. Check if process is running:
```bash
ps aux | grep automation_scheduler
```

2. Check logs for errors:
```bash
tail -100 /var/log/supervisor/automation.err.log
```

3. Restart scheduler:
```bash
sudo supervisorctl restart automation-scheduler
```

### Tokens Not Allocating

1. Check investment status:
```bash
mongo
use test_database
db.investments.find({"status": "pending"})
```

2. Check if 2 days have passed:
```python
# Investment purchaseDate should be >= 2 days old
```

3. Manually trigger:
```bash
curl -X POST https://your-domain.com/api/automation/allocate-tokens
```

### Rental Income Not Distributing

1. Check if today matches allocation day
2. Check if already distributed this month
3. Manually trigger for testing:
```bash
curl -X POST https://your-domain.com/api/automation/distribute-rental
```

## Security Considerations

1. **Payment Verification**: In production, integrate with actual bank APIs
2. **Signature Verification**: Use HMAC signatures for payment webhooks
3. **Rate Limiting**: Add rate limits to manual trigger endpoints
4. **Authentication**: Protect manual trigger endpoints with admin auth
5. **Audit Logs**: Log all automated actions for auditing

## Future Enhancements

1. **Dynamic Rental Rates**: Allow different rates per property
2. **Compounding**: Option to reinvest rental income
3. **Tax Deductions**: Automatic TDS calculations
4. **Reporting**: Monthly income reports via email
5. **Dashboard**: Admin dashboard for monitoring automation
6. **Alerts**: Alert admins on automation failures

## Support

For issues or questions:
- Check logs: `/var/log/supervisor/automation.out.log`
- Test manually: Use trigger endpoints
- Database queries: Use MongoDB shell
- Contact: support@estatecoin.com
