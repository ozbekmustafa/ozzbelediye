const express = require('express');
const router = express.Router();
const { body, validationResult } = require('express-validator');
const User = require('../models/User');
const { protect, authorize } = require('../middleware/auth');

// Tüm route'lar korumalı ve admin veya manager yetkisi gerektirir
router.use(protect);

// @route   GET /api/users
// @desc    Tüm kullanıcıları listele
// @access  Private (users:read)
router.get('/', authorize('users:read'), async (req, res) => {
  try {
    const { search, department, role, isActive, page = 1, limit = 10 } = req.query;

    // Filtreleme
    const query = {};

    if (search) {
      query.$or = [
        { firstName: { $regex: search, $options: 'i' } },
        { lastName: { $regex: search, $options: 'i' } },
        { email: { $regex: search, $options: 'i' } }
      ];
    }

    if (department && department !== '') {
      query.departments = department;
    }

    if (role && role !== '') {
      query.role = role;
    }

    if (isActive !== undefined && isActive !== '') {
      query.isActive = isActive === 'true';
    }

    // Sayfalama
    const skip = (page - 1) * limit;

    const users = await User.find(query)
      .populate('departments')
      .populate('createdBy', 'firstName lastName')
      .sort({ createdAt: -1 })
      .limit(parseInt(limit))
      .skip(skip);

    const total = await User.countDocuments(query);

    res.json({
      success: true,
      users,
      pagination: {
        page: parseInt(page),
        limit: parseInt(limit),
        total,
        pages: Math.ceil(total / limit)
      }
    });
  } catch (error) {
    console.error('Kullanıcı listesi hatası:', error);
    res.status(500).json({
      success: false,
      message: 'Sunucu hatası'
    });
  }
});

// @route   GET /api/users/:id
// @desc    Tek kullanıcı detayı
// @access  Private (users:read)
router.get('/:id', authorize('users:read'), async (req, res) => {
  try {
    const user = await User.findById(req.params.id)
      .populate('departments')
      .populate('createdBy', 'firstName lastName');

    if (!user) {
      return res.status(404).json({
        success: false,
        message: 'Kullanıcı bulunamadı'
      });
    }

    res.json({
      success: true,
      user
    });
  } catch (error) {
    console.error('Kullanıcı detay hatası:', error);
    res.status(500).json({
      success: false,
      message: 'Sunucu hatası'
    });
  }
});

// @route   POST /api/users
// @desc    Yeni kullanıcı oluştur
// @access  Private (users:manage)
router.post('/', authorize('users:manage'), [
  body('firstName').trim().notEmpty().withMessage('Ad zorunludur'),
  body('lastName').trim().notEmpty().withMessage('Soyad zorunludur'),
  body('email').isEmail().withMessage('Geçerli bir e-posta giriniz'),
  body('password').isLength({ min: 6 }).withMessage('Şifre en az 6 karakter olmalıdır'),
  body('role').isIn(['admin', 'manager', 'user']).withMessage('Geçersiz rol'),
  body('departments').optional().isArray().withMessage('Departmanlar dizi olmalıdır')
], async (req, res) => {
  try {
    const errors = validationResult(req);
    if (!errors.isEmpty()) {
      return res.status(400).json({
        success: false,
        message: errors.array()[0].msg
      });
    }

    const { firstName, lastName, email, password, phone, role, departments } = req.body;

    // E-posta kontrolü
    const existingUser = await User.findOne({ email });
    if (existingUser) {
      return res.status(400).json({
        success: false,
        message: 'Bu e-posta adresi zaten kullanımda'
      });
    }

    const user = await User.create({
      firstName,
      lastName,
      email,
      password,
      phone,
      role,
      departments: departments || [],
      createdBy: req.user._id
    });

    const userResponse = await User.findById(user._id).populate('departments');

    res.status(201).json({
      success: true,
      user: userResponse,
      message: 'Kullanıcı başarıyla oluşturuldu'
    });
  } catch (error) {
    console.error('Kullanıcı oluşturma hatası:', error);
    res.status(500).json({
      success: false,
      message: 'Sunucu hatası'
    });
  }
});

// @route   PUT /api/users/:id
// @desc    Kullanıcı güncelle
// @access  Private (users:manage)
router.put('/:id', authorize('users:manage'), [
  body('firstName').optional().trim().notEmpty().withMessage('Ad boş olamaz'),
  body('lastName').optional().trim().notEmpty().withMessage('Soyad boş olamaz'),
  body('email').optional().isEmail().withMessage('Geçerli bir e-posta giriniz'),
  body('role').optional().isIn(['admin', 'manager', 'user']).withMessage('Geçersiz rol'),
  body('departments').optional().isArray().withMessage('Departmanlar dizi olmalıdır')
], async (req, res) => {
  try {
    const errors = validationResult(req);
    if (!errors.isEmpty()) {
      return res.status(400).json({
        success: false,
        message: errors.array()[0].msg
      });
    }

    let user = await User.findById(req.params.id);

    if (!user) {
      return res.status(404).json({
        success: false,
        message: 'Kullanıcı bulunamadı'
      });
    }

    // E-posta değiştiriliyorsa, başka kullanıcıda var mı kontrol et
    if (req.body.email && req.body.email !== user.email) {
      const existingUser = await User.findOne({ email: req.body.email });
      if (existingUser) {
        return res.status(400).json({
          success: false,
          message: 'Bu e-posta adresi zaten kullanımda'
        });
      }
    }

    const { firstName, lastName, email, phone, role, departments, isActive } = req.body;

    const updateData = {};
    if (firstName) updateData.firstName = firstName;
    if (lastName) updateData.lastName = lastName;
    if (email) updateData.email = email;
    if (phone !== undefined) updateData.phone = phone;
    if (role) updateData.role = role;
    if (departments) updateData.departments = departments;
    if (isActive !== undefined) updateData.isActive = isActive;

    user = await User.findByIdAndUpdate(
      req.params.id,
      updateData,
      { new: true, runValidators: true }
    ).populate('departments');

    res.json({
      success: true,
      user,
      message: 'Kullanıcı başarıyla güncellendi'
    });
  } catch (error) {
    console.error('Kullanıcı güncelleme hatası:', error);
    res.status(500).json({
      success: false,
      message: 'Sunucu hatası'
    });
  }
});

// @route   DELETE /api/users/:id
// @desc    Kullanıcı sil
// @access  Private (users:manage)
router.delete('/:id', authorize('users:manage'), async (req, res) => {
  try {
    const user = await User.findById(req.params.id);

    if (!user) {
      return res.status(404).json({
        success: false,
        message: 'Kullanıcı bulunamadı'
      });
    }

    // Kendi hesabını silmeye çalışıyor mu?
    if (user._id.toString() === req.user._id.toString()) {
      return res.status(400).json({
        success: false,
        message: 'Kendi hesabınızı silemezsiniz'
      });
    }

    await User.findByIdAndDelete(req.params.id);

    res.json({
      success: true,
      message: 'Kullanıcı başarıyla silindi'
    });
  } catch (error) {
    console.error('Kullanıcı silme hatası:', error);
    res.status(500).json({
      success: false,
      message: 'Sunucu hatası'
    });
  }
});

// @route   PUT /api/users/:id/reset-password
// @desc    Kullanıcı şifresini sıfırla
// @access  Private (users:manage)
router.put('/:id/reset-password', authorize('users:manage'), [
  body('newPassword').isLength({ min: 6 }).withMessage('Şifre en az 6 karakter olmalıdır')
], async (req, res) => {
  try {
    const errors = validationResult(req);
    if (!errors.isEmpty()) {
      return res.status(400).json({
        success: false,
        message: errors.array()[0].msg
      });
    }

    const user = await User.findById(req.params.id).select('+password');

    if (!user) {
      return res.status(404).json({
        success: false,
        message: 'Kullanıcı bulunamadı'
      });
    }

    user.password = req.body.newPassword;
    await user.save();

    res.json({
      success: true,
      message: 'Şifre başarıyla sıfırlandı'
    });
  } catch (error) {
    console.error('Şifre sıfırlama hatası:', error);
    res.status(500).json({
      success: false,
      message: 'Sunucu hatası'
    });
  }
});

module.exports = router;

