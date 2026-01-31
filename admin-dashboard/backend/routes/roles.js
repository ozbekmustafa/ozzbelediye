const express = require('express');
const router = express.Router();
const Role = require('../models/Role');
const { protect, authorize } = require('../middleware/auth');

// Tüm route'lar korumalı ve admin veya manager yetkisi gerektirir
router.use(protect);

// @route   GET /api/roles
// @desc    Tüm rolleri listele
// @access  Private (roles:manage)
router.get('/', authorize('roles:manage'), async (req, res) => {
    try {
        const roles = await Role.find().sort({ createdAt: 1 });
        res.json({
            success: true,
            roles
        });
    } catch (error) {
        console.error('Rol listesi hatası:', error);
        res.status(500).json({
            success: false,
            message: 'Sunucu hatası'
        });
    }
});

// @route   GET /api/roles/:id
// @desc    Tek rol detayı
// @access  Private (roles:manage)
router.get('/:id', authorize('roles:manage'), async (req, res) => {
    try {
        const role = await Role.findById(req.params.id);
        if (!role) {
            return res.status(404).json({
                success: false,
                message: 'Rol bulunamadı'
            });
        }
        res.json({
            success: true,
            role
        });
    } catch (error) {
        console.error('Rol detay hatası:', error);
        res.status(500).json({
            success: false,
            message: 'Sunucu hatası'
        });
    }
});

// @route   PUT /api/roles/:id
// @desc    Rol güncelle (Yalnızca yetkiler)
// @access  Private (roles:manage)
router.put('/:id', authorize('roles:manage'), async (req, res) => {
    try {
        const { permissions, description } = req.body;

        const role = await Role.findByIdAndUpdate(
            req.params.id,
            { permissions, description },
            { new: true, runValidators: true }
        );

        if (!role) {
            return res.status(404).json({
                success: false,
                message: 'Rol bulunamadı'
            });
        }

        res.json({
            success: true,
            role,
            message: 'Rol başarıyla güncellendi'
        });
    } catch (error) {
        console.error('Rol güncelleme hatası:', error);
        res.status(500).json({
            success: false,
            message: 'Sunucu hatası'
        });
    }
});

module.exports = router;
