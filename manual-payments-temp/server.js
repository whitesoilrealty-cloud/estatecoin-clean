const express = require('express');
const bodyParser = require('body-parser');
const dotenv = require('dotenv');
const mongoose = require('mongoose');
const cors = require('cors');
const jwt = require('jsonwebtoken');
const path = require('path');
const { v4: uuidv4 } = require('uuid');
const nodemailer = require('nodemailer');
dotenv.config();

const User = require('./models/user');
const Tx = require('./models/tx');

const app = express();
app.use(bodyParser.json());
app.use(cors());
app.use('/admin-static', express.static(path.join(__dirname, 'public')));

const {
  MONGODB_URI, ADMIN_PASSWORD, JWT_SECRET, PORT = 5001,
  SMTP_SERVICE, SMTP_USER, SMTP_PASS, ADMIN_EMAIL, SENDER_NAME
} = process.env;

if (!MONGODB_URI) { console.error('MONGODB_URI not set'); process.exit(1); }
if (!ADMIN_PASSWORD) { console.error('ADMIN_PASSWORD not set'); process.exit(1); }
if (!JWT_SECRET) { console.error('JWT_SECRET not set'); process.exit(1); }
if (!SMTP_USER || !SMTP_PASS || !ADMIN_EMAIL) { console.error('SMTP settings not set in .env'); /* don't exit to allow testing without email */ }

mongoose.connect(MONGODB_URI).then(() => console.log('Connected to MongoDB')).catch(err => {
  console.error('MongoDB connection error', err); process.exit(1);
});

// Setup transporter if SMTP creds present
let transporter = null;
if (SMTP_USER && SMTP_PASS) {
  transporter = nodemailer.createTransport({
    service: SMTP_SERVICE || 'gmail',
    auth: { user: SMTP_USER, pass: SMTP_PASS }
  });
  transporter.verify().then(() => console.log('SMTP transporter ready')).catch(err => console.warn('SMTP verify failed:', err.message));
}

// Helper: send admin email
async function sendAdminEmail(subject, textBody, htmlBody) {
  if (!transporter) {
    console.warn('No transporter configured; skipping email for', subject);
    return;
  }
  const mail = {
    from: `${SENDER_NAME || 'EstateCoin'} <${SMTP_USER}>`,
    to: ADMIN_EMAIL,
    subject,
    text: textBody,
    html: htmlBody
  };
  try {
    const info = await transporter.sendMail(mail);
    console.log('Email sent:', info.messageId);
  } catch (err) {
    console.error('Failed to send email:', err);
  }
}

// --- Helper: admin auth token generation (password stored in env)
// In production, replace with a proper admin user store.
app.post('/api/admin/login', async (req, res) => {
  const { password } = req.body;
  if (!password) return res.status(400).json({ error: 'password required' });
  if (password !== ADMIN_PASSWORD) return res.status(401).json({ error: 'invalid' });
  const token = jwt.sign({ role: 'admin' }, JWT_SECRET, { expiresIn: '8h' });
  res.json({ token });
});

function adminAuth(req, res, next) {
  const h = req.headers.authorization;
  if (!h) return res.status(401).json({ error: 'authorization header missing' });
  const parts = h.split(' ');
  if (parts.length !== 2) return res.status(401).json({ error: 'invalid header' });
  const token = parts[1];
  try {
    const payload = jwt.verify(token, JWT_SECRET);
    if (payload.role !== 'admin') return res.status(403).json({ error: 'forbidden' });
    next();
  } catch (err) {
    return res.status(401).json({ error: 'invalid token' });
  }
}

// --- User endpoints
app.post('/api/user', async (req, res) => {
  const { userId, name } = req.body;
  if (!userId) return res.status(400).json({ error: 'userId required' });
  let user = await User.findOne({ userId });
  if (!user) {
    user = new User({ userId, name: name || 'NoName', balance: 0 });
    await user.save();
  }
  res.json(user);
});

app.get('/api/user/:userId', async (req, res) => {
  const { userId } = req.params;
  const user = await User.findOne({ userId });
  if (!user) return res.status(404).json({ error: 'not found' });
  const txs = await Tx.find({ userId }).sort({ createdAt: -1 }).limit(50);
  res.json({ user, txs });
});

// --- Deposit request (manual): user submits deposit info after bank transfer
app.post('/api/deposit', async (req, res) => {
  const { userId, amount, txnRef, notes } = req.body;
  if (!userId || !amount) return res.status(400).json({ error: 'userId and amount required' });
  const user = await User.findOne({ userId });
  if (!user) return res.status(404).json({ error: 'user not found' });

  const tx = new Tx({
    txId: 'DEP_' + uuidv4(),
    userId,
    type: 'DEPOSIT',
    amount,
    status: 'PENDING',
    meta: { txnRef: txnRef || null, notes: notes || null }
  });
  await tx.save();

  // Send email to admin
  const subject = `New Deposit Request — ${userId} — ₹${tx.amount}`;
  const text = `New deposit request\nUser: ${userId}\nAmount: ₹${tx.amount}\nRef: ${txnRef || 'N/A'}\nTime: ${tx.createdAt}`;
  const html = `<h2>New Deposit Request</h2><p><strong>User:</strong> ${userId}</p><p><strong>Amount:</strong> ₹${tx.amount}</p><p><strong>Ref:</strong> ${txnRef || 'N/A'}</p><p><a href="/admin">Open Admin Dashboard</a></p>`;
  sendAdminEmail(subject, text, html);

  res.json({ status: 'pending', tx });
});

// --- Withdraw request (manual): user requests withdrawal, admin will process
app.post('/api/withdraw', async (req, res) => {
  const { userId, amount, account, ifsc, notes } = req.body;
  if (!userId || !amount || !account || !ifsc) return res.status(400).json({ error: 'missing fields' });
  const user = await User.findOne({ userId });
  if (!user) return res.status(404).json({ error: 'user not found' });
  if (user.balance < amount) return res.status(400).json({ error: 'insufficient balance' });

  const tx = new Tx({
    txId: 'WDL_' + uuidv4(),
    userId,
    type: 'WITHDRAWAL',
    amount,
    status: 'PENDING',
    meta: { account, ifsc, notes: notes || null }
  });
  await tx.save();

  // Send email to admin
  const subject = `New Withdrawal Request — ${userId} — ₹${tx.amount}`;
  const text = `New withdrawal request\nUser: ${userId}\nAmount: ₹${tx.amount}\nAccount: ${account}\nIFSC: ${ifsc}\nTime: ${tx.createdAt}`;
  const html = `<h2>New Withdrawal Request</h2><p><strong>User:</strong> ${userId}</p><p><strong>Amount:</strong> ₹${tx.amount}</p><p><strong>Account:</strong> ${account}</p><p><strong>IFSC:</strong> ${ifsc}</p><p><a href="/admin">Open Admin Dashboard</a></p>`;
  sendAdminEmail(subject, text, html);

  res.json({ status: 'pending', tx });
});

// --- Admin endpoints to list and act on transactions
app.get('/api/admin/txs', adminAuth, async (req, res) => {
  const txs = await Tx.find({ status: 'PENDING' }).sort({ createdAt: 1 }).limit(200);
  res.json({ txs });
});

app.post('/api/admin/txs/:id/approve', adminAuth, async (req, res) => {
  const { id } = req.params;
  const tx = await Tx.findOne({ txId: id });
  if (!tx) return res.status(404).json({ error: 'tx not found' });
  if (tx.status !== 'PENDING') return res.status(400).json({ error: 'not pending' });

  // Approve deposit: credit user balance
  if (tx.type === 'DEPOSIT') {
    const user = await User.findOne({ userId: tx.userId });
    user.balance += tx.amount;
    await user.save();
    tx.status = 'COMPLETED';
    tx.processedAt = new Date();
    tx.adminAction = { action: 'approved' };
    await tx.save();
    return res.json({ status: 'credited', user, tx });
  }

  // Approve withdrawal: debit balance and mark tx completed
  if (tx.type === 'WITHDRAWAL') {
    const user = await User.findOne({ userId: tx.userId });
    if (user.balance < tx.amount) return res.status(400).json({ error: 'insufficient balance' });
    user.balance -= tx.amount;
    await user.save();
    tx.status = 'COMPLETED';
    tx.processedAt = new Date();
    tx.adminAction = { action: 'approved' };
    await tx.save();
    // In manual flow, admin should also make bank transfer externally and add notes
    return res.json({ status: 'debited', user, tx });
  }

  res.status(400).json({ error: 'unknown tx type' });
});

app.post('/api/admin/txs/:id/reject', adminAuth, async (req, res) => {
  const { id } = req.params;
  const { reason } = req.body;
  const tx = await Tx.findOne({ txId: id });
  if (!tx) return res.status(404).json({ error: 'tx not found' });
  if (tx.status !== 'PENDING') return res.status(400).json({ error: 'not pending' });
  tx.status = 'REJECTED';
  tx.processedAt = new Date();
  tx.adminAction = { action: 'rejected', reason: reason || null };
  await tx.save();
  res.json({ status: 'rejected', tx });
});

// Serve the admin UI (simple single-page)
app.get('/admin', (req, res) => {
  res.sendFile(path.join(__dirname, 'public', 'admin.html'));
});

app.listen(PORT, () => console.log('Server listening on port', PORT));
