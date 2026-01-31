# Admin Dashboard Backend

Belediye İletişim Merkezi Admin Panel Backend API

## 🚀 Kurulum

1. Bağımlılıkları yükleyin:
```bash
npm install
```

2. `.env` dosyası oluşturun:
```bash
cp .env.example .env
```

3. `.env` dosyasını düzenleyin:
```env
PORT=5001
MONGODB_URI=mongodb://localhost:27017/admin-dashboard
JWT_SECRET=your_super_secret_jwt_key_change_this_in_production
JWT_EXPIRE=7d
NODE_ENV=development
```

4. MongoDB'nin çalıştığından emin olun.

5. Server'ı başlatın:
```bash
# Geliştirme modu
npm run dev

# Production modu
npm start
```

## 📋 Varsayılan Admin Hesabı

İlk çalıştırmada otomatik olarak bir admin hesabı oluşturulur:

- **E-posta:** admin@belediye.com
- **Şifre:** admin123

⚠️ **ÖNEMLİ:** İlk girişten sonra şifrenizi değiştirin!

## 🔌 API Endpoints

### Authentication
- `POST /api/auth/login` - Giriş yap
- `GET /api/auth/me` - Mevcut kullanıcı bilgisi
- `PUT /api/auth/update-profile` - Profil güncelle
- `PUT /api/auth/change-password` - Şifre değiştir

### Users
- `GET /api/users` - Tüm kullanıcıları listele (Admin, Manager)
- `GET /api/users/:id` - Kullanıcı detayı (Admin, Manager)
- `POST /api/users` - Yeni kullanıcı oluştur (Admin)
- `PUT /api/users/:id` - Kullanıcı güncelle (Admin)
- `DELETE /api/users/:id` - Kullanıcı sil (Admin)
- `PUT /api/users/:id/reset-password` - Şifre sıfırla (Admin)

### Departments
- `GET /api/departments` - Tüm departmanları listele
- `GET /api/departments/:id` - Departman detayı
- `POST /api/departments` - Yeni departman oluştur (Admin, Manager)
- `PUT /api/departments/:id` - Departman güncelle (Admin, Manager)
- `DELETE /api/departments/:id` - Departman sil (Admin)
- `GET /api/departments/:id/users` - Departmandaki kullanıcılar

## 🔐 Güvenlik Özellikleri

- JWT token tabanlı authentication
- Bcrypt ile şifre hashleme
- Helmet.js ile HTTP header güvenliği
- CORS koruması
- Rate limiting (15 dakikada 100 istek)
- Input validation
- Role-based access control (Admin, Manager, User)

## 👥 Roller

1. **Admin**: Tüm yetkilere sahip
2. **Manager**: Kullanıcı ve departman görüntüleme, departman oluşturma
3. **User**: Sadece kendi profilini yönetebilir

## 🗄️ Database Modelleri

### User
- firstName, lastName, email, password
- phone, role, departments[]
- isActive, lastLogin
- timestamps

### Department
- name, code, description
- isActive, createdBy
- timestamps

