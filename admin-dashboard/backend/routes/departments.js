const express = require('express');
const router = express.Router();
const { body, validationResult } = require('express-validator');
const Department = require('../models/Department');
const User = require('../models/User');
const { protect, authorize } = require('../middleware/auth');

// Tüm route'lar korumalı
router.use(protect);

// @route   GET /api/departments
// @desc    Tüm departmanları listele
// @access  Private
router.get('/', async (req, res) => {
  try {
    const { search, isActive, page = 1, limit = 10, all } = req.query;

    // Filtreleme
    const query = {};

    if (search) {
      query.$or = [
        { name: { $regex: search, $options: 'i' } },
        { code: { $regex: search, $options: 'i' } },
        { description: { $regex: search, $options: 'i' } }
      ];
    }

    if (isActive !== undefined && isActive !== '') {
      query.isActive = isActive === 'true';
    }

    // Eğer 'all' parametresi varsa sayfalama yapma
    if (all === 'true') {
      const departments = await Department.find(query)
        .populate('createdBy', 'firstName lastName')
        .sort({ name: 1 });

      return res.json({
        success: true,
        departments
      });
    }

    // Sayfalama
    const skip = (page - 1) * limit;

    const departments = await Department.find(query)
      .populate('createdBy', 'firstName lastName')
      .sort({ createdAt: -1 })
      .limit(parseInt(limit))
      .skip(skip);

    const total = await Department.countDocuments(query);

    // Her departman için kullanıcı sayısı hesapla
    const departmentsWithCounts = await Promise.all(
      departments.map(async (dept) => {
        const userCount = await User.countDocuments({ departments: dept._id });
        return {
          ...dept.toObject(),
          userCount
        };
      })
    );

    res.json({
      success: true,
      departments: departmentsWithCounts,
      pagination: {
        page: parseInt(page),
        limit: parseInt(limit),
        total,
        pages: Math.ceil(total / limit)
      }
    });
  } catch (error) {
    console.error('Departman listesi hatası:', error);
    res.status(500).json({
      success: false,
      message: 'Sunucu hatası'
    });
  }
});

// @route   GET /api/departments/:id
// @desc    Tek departman detayı
// @access  Private
router.get('/:id', async (req, res) => {
  try {
    const department = await Department.findById(req.params.id)
      .populate('createdBy', 'firstName lastName');

    if (!department) {
      return res.status(404).json({
        success: false,
        message: 'Departman bulunamadı'
      });
    }

    // Bu departmandaki kullanıcıları getir
    const users = await User.find({ departments: department._id })
      .select('firstName lastName email role isActive');

    res.json({
      success: true,
      department: {
        ...department.toObject(),
        users
      }
    });
  } catch (error) {
    console.error('Departman detay hatası:', error);
    res.status(500).json({
      success: false,
      message: 'Sunucu hatası'
    });
  }
});

// @route   POST /api/departments
// @desc    Yeni departman oluştur
// @access  Private (departments:manage)
router.post('/', authorize('departments:manage'), [
  body('name').trim().notEmpty().withMessage('Departman adı zorunludur'),
  body('code').trim().notEmpty().withMessage('Departman kodu zorunludur')
    .isLength({ min: 2, max: 10 }).withMessage('Departman kodu 2-10 karakter olmalıdır'),
  body('description').optional().trim()
], async (req, res) => {
  try {
    const errors = validationResult(req);
    if (!errors.isEmpty()) {
      return res.status(400).json({
        success: false,
        message: errors.array()[0].msg
      });
    }

    const { name, code, description } = req.body;

    // Departman adı kontrolü
    const existingName = await Department.findOne({ name });
    if (existingName) {
      return res.status(400).json({
        success: false,
        message: 'Bu departman adı zaten kullanımda'
      });
    }

    // Departman kodu kontrolü
    const existingCode = await Department.findOne({ code: code.toUpperCase() });
    if (existingCode) {
      return res.status(400).json({
        success: false,
        message: 'Bu departman kodu zaten kullanımda'
      });
    }

    const department = await Department.create({
      name,
      code: code.toUpperCase(),
      description,
      createdBy: req.user._id
    });

    const departmentResponse = await Department.findById(department._id)
      .populate('createdBy', 'firstName lastName');

    res.status(201).json({
      success: true,
      department: departmentResponse,
      message: 'Departman başarıyla oluşturuldu'
    });
  } catch (error) {
    console.error('Departman oluşturma hatası:', error);
    res.status(500).json({
      success: false,
      message: 'Sunucu hatası'
    });
  }
});

// @route   PUT /api/departments/:id
// @desc    Departman güncelle
// @access  Private (departments:manage)
router.put('/:id', authorize('departments:manage'), [
  body('name').optional().trim().notEmpty().withMessage('Departman adı boş olamaz'),
  body('code').optional().trim().notEmpty().withMessage('Departman kodu boş olamaz')
    .isLength({ min: 2, max: 10 }).withMessage('Departman kodu 2-10 karakter olmalıdır'),
  body('description').optional().trim()
], async (req, res) => {
  try {
    const errors = validationResult(req);
    if (!errors.isEmpty()) {
      return res.status(400).json({
        success: false,
        message: errors.array()[0].msg
      });
    }

    let department = await Department.findById(req.params.id);

    if (!department) {
      return res.status(404).json({
        success: false,
        message: 'Departman bulunamadı'
      });
    }

    // Departman adı değiştiriliyorsa, başka departmanda var mı kontrol et
    if (req.body.name && req.body.name !== department.name) {
      const existingName = await Department.findOne({ name: req.body.name });
      if (existingName) {
        return res.status(400).json({
          success: false,
          message: 'Bu departman adı zaten kullanımda'
        });
      }
    }

    // Departman kodu değiştiriliyorsa, başka departmanda var mı kontrol et
    if (req.body.code && req.body.code.toUpperCase() !== department.code) {
      const existingCode = await Department.findOne({ code: req.body.code.toUpperCase() });
      if (existingCode) {
        return res.status(400).json({
          success: false,
          message: 'Bu departman kodu zaten kullanımda'
        });
      }
    }

    const { name, code, description, isActive } = req.body;

    const updateData = {};
    if (name) updateData.name = name;
    if (code) updateData.code = code.toUpperCase();
    if (description !== undefined) updateData.description = description;
    if (isActive !== undefined) updateData.isActive = isActive;

    department = await Department.findByIdAndUpdate(
      req.params.id,
      updateData,
      { new: true, runValidators: true }
    ).populate('createdBy', 'firstName lastName');

    res.json({
      success: true,
      department,
      message: 'Departman başarıyla güncellendi'
    });
  } catch (error) {
    console.error('Departman güncelleme hatası:', error);
    res.status(500).json({
      success: false,
      message: 'Sunucu hatası'
    });
  }
});

// @route   DELETE /api/departments/:id
// @desc    Departman sil
// @access  Private (departments:manage)
router.delete('/:id', authorize('departments:manage'), async (req, res) => {
  try {
    const department = await Department.findById(req.params.id);

    if (!department) {
      return res.status(404).json({
        success: false,
        message: 'Departman bulunamadı'
      });
    }

    // Bu departmanda kullanıcı var mı kontrol et
    const userCount = await User.countDocuments({ departments: department._id });

    if (userCount > 0) {
      return res.status(400).json({
        success: false,
        message: `Bu departmanda ${userCount} kullanıcı bulunmaktadır. Önce kullanıcıları başka departmanlara aktarın.`
      });
    }

    await Department.findByIdAndDelete(req.params.id);

    res.json({
      success: true,
      message: 'Departman başarıyla silindi'
    });
  } catch (error) {
    console.error('Departman silme hatası:', error);
    res.status(500).json({
      success: false,
      message: 'Sunucu hatası'
    });
  }
});

// @route   GET /api/departments/:id/users
// @desc    Departmandaki kullanıcıları listele
// @access  Private
router.get('/:id/users', async (req, res) => {
  try {
    const department = await Department.findById(req.params.id);

    if (!department) {
      return res.status(404).json({
        success: false,
        message: 'Departman bulunamadı'
      });
    }

    const users = await User.find({ departments: department._id })
      .select('firstName lastName email phone role isActive lastLogin')
      .sort({ lastName: 1, firstName: 1 });

    res.json({
      success: true,
      users
    });
  } catch (error) {
    console.error('Departman kullanıcıları hatası:', error);
    res.status(500).json({
      success: false,
      message: 'Sunucu hatası'
    });
  }
});

module.exports = router;

