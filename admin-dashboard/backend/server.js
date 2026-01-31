const express = require('express');
const mongoose = require('mongoose');
const cors = require('cors');
const helmet = require('helmet');
const rateLimit = require('express-rate-limit');
const path = require('path');
require('dotenv').config({ path: path.join(__dirname, '.env') });

const errorHandler = require('./middleware/errorHandler');

const app = express();

// Güvenlik middleware'leri
app.use(helmet());
// CORS yapılandırması - Origin'i normalize et (sonundaki slash'i kaldır)
const corsOptions = {
  origin: (origin, callback) => {
    // Origin'i normalize et (sonundaki slash'i kaldır)
    const normalizeOrigin = (url) => {
      if (!url) return url;
      return url.endsWith('/') ? url.slice(0, -1) : url;
    };

    const allowedOrigins = [
      process.env.FRONTEND_URL,
      'http://localhost:3000',
      'http://localhost:3001',
      'http://127.0.0.1:3000',
      'http://127.0.0.1:3001',
      'http://192.168.0.26:3000',
      'http://192.168.0.26:3001'
    ]
      .filter(Boolean) // undefined/null değerleri kaldır
      .map(normalizeOrigin); // Her birini normalize et

    // Eğer origin yoksa (örneğin Postman gibi araçlardan), izin ver
    if (!origin) {
      return callback(null, true);
    }

    const normalizedOrigin = normalizeOrigin(origin);

    if (allowedOrigins.includes(normalizedOrigin)) {
      callback(null, normalizedOrigin);
    } else {
      callback(new Error('CORS policy tarafından izin verilmedi'));
    }
  },
  credentials: true,
  methods: ['GET', 'POST', 'PUT', 'PATCH', 'DELETE', 'OPTIONS'],
  allowedHeaders: ['Content-Type', 'Authorization']
};

app.use(cors(corsOptions));

// Rate limiting
const limiter = rateLimit({
  windowMs: 15 * 60 * 1000, // 15 dakika
  max: 10000, // IP başına maksimum istek
  message: 'Bu IP adresinden çok fazla istek gönderildi, lütfen daha sonra tekrar deneyin.'
});

app.use('/', limiter);

// Body parser
app.use(express.json());
app.use(express.urlencoded({ extended: true }));

// Routes
app.use('/auth', require('./routes/auth'));
app.use('/users', require('./routes/users'));
app.use('/roles', require('./routes/roles'));
app.use('/departments', require('./routes/departments'));
app.use('/conversations', require('./routes/conversations'));
app.use('/settings', require('./routes/settings'));

// Health check endpoint
app.get('/health', (req, res) => {
  res.json({
    success: true,
    message: 'Admin Dashboard API çalışıyor',
    timestamp: new Date().toISOString()
  });
});

// 404 handler
app.use((req, res) => {
  res.status(404).json({
    success: false,
    message: 'API endpoint bulunamadı'
  });
});

// Error handler
app.use(errorHandler);

// MongoDB bağlantısı
const connectDB = async () => {
  try {
    const conn = await mongoose.connect(process.env.MONGODB_URI);

    console.log(`MongoDB bağlantısı başarılı: ${conn.connection.host}`);

    // Başlangıç verilerini oluştur
    await createInitialData();
  } catch (error) {
    console.error(`MongoDB bağlantı hatası: ${error.message}`);
    process.exit(1);
  }
};

// İlk admin kullanıcısını ve rolleri oluştur
const createInitialData = async () => {
  try {
    await createInitialRoles();
    await createInitialAdmin();
  } catch (error) {
    console.error('Initial data oluşturma hatası:', error.message);
  }
};

// İlk rolleri oluştur
const createInitialRoles = async () => {
  try {
    const Role = require('./models/Role');
    const rolesCount = await Role.countDocuments();

    if (rolesCount === 0) {
      const initialRoles = [
        {
          name: 'admin',
          description: 'Sistem Yöneticisi - Tüm yetkilere sahip',
          permissions: ['dashboard:view', 'users:read', 'users:manage', 'departments:manage', 'conversations:manage', 'roles:manage', 'settings:manage']
        },
        {
          name: 'manager',
          description: 'Birim Müdürü - Kullanıcı ve departman yönetimi yapabilir',
          permissions: ['dashboard:view', 'users:read', 'users:manage', 'departments:manage', 'conversations:manage']
        },
        {
          name: 'user',
          description: 'Belediye Personeli - Sadece atanmış konuşmaları yönetebilir',
          permissions: ['dashboard:view', 'conversations:manage']
        }
      ];

      await Role.insertMany(initialRoles);
      console.log('✅ Varsayılan roller oluşturuldu.');
    }
  } catch (error) {
    console.error('Rolleri oluşturma hatası:', error.message);
  }
};

// İlk admin kullanıcısını oluştur
const createInitialAdmin = async () => {
  try {
    const User = require('./models/User');
    const adminCount = await User.countDocuments({ role: 'admin' });

    if (adminCount === 0) {
      await User.create({
        firstName: 'Admin',
        lastName: 'Kullanıcı',
        email: 'admin@belediye.com',
        password: 'admin123',
        role: 'admin',
        isActive: true
      });
      console.log('✅ İlk admin kullanıcı oluşturuldu: admin@belediye.com / admin123');
    }
  } catch (error) {
    console.error('İlk admin oluşturma hatası:', error.message);
  }
};

// Server'ı başlat
const PORT = process.env.PORT || 5001;

const startServer = async () => {
  await connectDB();

  app.listen(PORT, '0.0.0.0', () => {
    console.log(`
╔════════════════════════════════════════════════════╗
║   🏛️  Belediye İletişim Merkezi Admin Panel API   ║
║   🚀 Server çalışıyor: http://192.168.0.26:${PORT}     ║
║   📚 Environment: ${process.env.NODE_ENV || 'development'}                    ║
╚════════════════════════════════════════════════════╝
    `);
  });
};

startServer();

// Graceful shutdown
process.on('SIGTERM', () => {
  console.log('SIGTERM sinyali alındı. Server kapatılıyor...');
  mongoose.connection.close(() => {
    console.log('MongoDB bağlantısı kapatıldı.');
    process.exit(0);
  });
});

