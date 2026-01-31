const mongoose = require('mongoose');
const path = require('path');
require('dotenv').config({ path: path.join(__dirname, '.env') });

const Role = require('./models/Role');

const updatePermissions = async () => {
    try {
        await mongoose.connect(process.env.MONGODB_URI);
        console.log('MongoDB bağlantısı başarılı.');

        const adminRole = await Role.findOne({ name: 'admin' });
        if (adminRole) {
            const requiredPermissions = [
                'dashboard:view',
                'users:read',
                'users:manage',
                'departments:manage',
                'conversations:manage',
                'roles:manage',
                'settings:manage'
            ];

            // Sadece eksik olanları ekle
            const updatedPermissions = [...new Set([...adminRole.permissions, ...requiredPermissions])];

            adminRole.permissions = updatedPermissions;
            await adminRole.save();
            console.log('✅ Admin rolü yetkileri güncellendi:', updatedPermissions);
        } else {
            console.log('❌ Admin rolü bulunamadı.');
        }

        await mongoose.connection.close();
    } catch (error) {
        console.error('Hata:', error);
        process.exit(1);
    }
};

updatePermissions();
