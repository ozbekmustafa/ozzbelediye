const jwt = require('jsonwebtoken');
const User = require('../models/User');

// Token doğrulama ve kullanıcı kontrolü
exports.protect = async (req, res, next) => {
  try {
    let token;

    // Token'ı header'dan al
    if (req.headers.authorization && req.headers.authorization.startsWith('Bearer')) {
      token = req.headers.authorization.split(' ')[1];
    }

    // Token yoksa hata döndür
    if (!token) {
      return res.status(401).json({
        success: false,
        message: 'Bu işlem için giriş yapmanız gerekiyor'
      });
    }

    try {
      // Token'ı doğrula
      const decoded = jwt.verify(token, process.env.JWT_SECRET);

      // Kullanıcıyı bul ve req'e ekle (departments'ı populate et)
      req.user = await User.findById(decoded.id).select('-password').populate('departments');

      if (!req.user) {
        return res.status(401).json({
          success: false,
          message: 'Kullanıcı bulunamadı'
        });
      }

      if (!req.user.isActive) {
        return res.status(401).json({
          success: false,
          message: 'Hesabınız aktif değil'
        });
      }

      next();
    } catch (error) {
      return res.status(401).json({
        success: false,
        message: 'Geçersiz veya süresi dolmuş token'
      });
    }
  } catch (error) {
    console.error('Auth middleware hatası:', error);
    return res.status(500).json({
      success: false,
      message: 'Sunucu hatası'
    });
  }
};

// Yetki/İzin kontrolü
exports.authorize = (...requiredPermissions) => {
  return async (req, res, next) => {
    try {
      if (!req.user) {
        return res.status(401).json({
          success: false,
          message: 'Giriş yapmanız gerekiyor'
        });
      }

      // Admin her şeye yetkilidir (Opsiyonel: İsterseniz bunu da database'e bırakabilirsiniz)
      if (req.user.role === 'admin') {
        return next();
      }

      const Role = require('../models/Role');
      const roleData = await Role.findOne({ name: req.user.role });

      if (!roleData) {
        return res.status(403).json({
          success: false,
          message: 'Rol yetkileri tanımlanmamış'
        });
      }

      // Gerekli izinlerden en az birine sahip mi kontrol et
      const hasPermission = requiredPermissions.some(perm =>
        roleData.permissions.includes(perm)
      );

      if (!hasPermission) {
        return res.status(403).json({
          success: false,
          message: 'Bu işlem için yetkiniz yok'
        });
      }

      next();
    } catch (error) {
      console.error('Yetkilendirme hatası:', error);
      return res.status(500).json({
        success: false,
        message: 'Yetki kontrolü sırasında bir hata oluştu'
      });
    }
  };
};

