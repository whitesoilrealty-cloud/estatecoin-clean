# Manual Payments with Email Notifications (Emergent-ready)

This project is the manual deposit & withdrawal system with admin email notifications via Gmail SMTP (Nodemailer).
It is designed to be deployed on Emergent or any Node hosting with MongoDB available.

## Features
- Manual deposit & withdrawal flow
- Admin UI to approve/reject transactions
- Automatic email notification to ADMIN_EMAIL when a new deposit or withdrawal is created
- Clean HTML + text hybrid email compatible with most mail clients
- Environment variables for easy Emergent setup

## Setup
1. Install Node.js 18+ and MongoDB (or use Atlas).
2. `npm install`
3. Copy `.env.example` -> `.env` and fill values (see below).
4. Start server: `node server.js`
5. Admin UI: `http://localhost:5001/admin`

## Gmail App Password
Google requires an App Password for SMTP if you have 2FA enabled. Generate it from Google Account > Security > App passwords.
Put the 16-character app password into `SMTP_PASS` in `.env`.

## .env example variables
- MONGODB_URI - MongoDB connection string
- ADMIN_PASSWORD - admin password for the admin UI
- JWT_SECRET - JWT secret for admin tokens
- PORT - server port (default 5001)
- SMTP_SERVICE - gmail
- SMTP_USER - your gmail address (e.g., your@gmail.com)
- SMTP_PASS - app password from Gmail
- ADMIN_EMAIL - whitesoilrealty@gmail.com
- SENDER_NAME - EstateCoin Notification

