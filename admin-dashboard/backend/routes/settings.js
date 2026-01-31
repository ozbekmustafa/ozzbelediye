const express = require('express');
const router = express.Router();
const { protect, authorize } = require('../middleware/auth');
const Setting = require('../models/Setting');
// @desc    Get system settings
// @route   GET /settings
router.get('/', protect, authorize('settings:manage'), async (req, res) => {
    try {
        let settings = await Setting.find();

        // Frontend'in beklediği formatta objeye dönüştür
        const config = {};
        settings.forEach(s => {
            config[s.key] = s.value;
        });

        res.json({
            success: true,
            data: config
        });
    } catch (error) {
        console.error('Ayarlar okunurken hata:', error);
        res.status(500).json({
            success: false,
            message: 'Sunucu hatası: Ayarlar okunamadı'
        });
    }
});

// @desc    Update system settings
// @route   PUT /settings
router.put('/', protect, authorize('settings:manage'), async (req, res) => {
    try {
        const updates = req.body;

        for (const [key, value] of Object.entries(updates)) {
            await Setting.findOneAndUpdate(
                { key },
                { value },
                { upsert: true }
            );
        }

        res.json({
            success: true,
            message: 'Ayarlar başarıyla güncellendi'
        });
    } catch (error) {
        console.error('Ayarlar güncellenirken hata:', error);
        res.status(500).json({
            success: false,
            message: 'Sunucu hatası: Ayarlar güncellenemedi'
        });
    }
});

module.exports = router;
