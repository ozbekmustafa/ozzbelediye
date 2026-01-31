const mongoose = require('mongoose');

const departmentSchema = new mongoose.Schema({
  name: {
    type: String,
    required: [true, 'Departman adı zorunludur'],
    unique: true,
    trim: true,
    index: true
  },
  description: {
    type: String,
    trim: true
  },
  code: {
    type: String,
    required: [true, 'Departman kodu zorunludur'],
    unique: true,
    trim: true,
    uppercase: true,
    index: true
  },
  isActive: {
    type: Boolean,
    default: true
  },
  createdBy: {
    type: mongoose.Schema.Types.ObjectId,
    ref: 'User'
  }
}, {
  timestamps: true
});

// İndeksler otomatik olarak unique: true ile oluşturuldu

module.exports = mongoose.model('Department', departmentSchema);

