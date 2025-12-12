const mongoose = require('mongoose');
const Schema = mongoose.Schema;

const TxSchema = new Schema({
  txId: { type: String, unique: true },
  userId: String,
  type: String, // DEPOSIT or WITHDRAWAL
  amount: Number,
  status: String, // PENDING, COMPLETED, REJECTED
  meta: Schema.Types.Mixed,
  adminAction: Schema.Types.Mixed,
  processedAt: Date,
  createdAt: { type: Date, default: Date.now }
});

module.exports = mongoose.model('Tx', TxSchema);
