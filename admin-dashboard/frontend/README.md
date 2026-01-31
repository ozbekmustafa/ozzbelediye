# Admin Dashboard Frontend

Belediye İletişim Merkezi Admin Panel Frontend - React + Vite

## 🚀 Kurulum

1. Bağımlılıkları yükleyin:
```bash
npm install
```

2. Geliştirme sunucusunu başlatın:
```bash
npm run dev
```

Frontend **http://localhost:3001** adresinde çalışacaktır.

## 📦 Kullanılan Teknolojiler

- **React 18** - UI Framework
- **Vite** - Build Tool & Dev Server
- **React Router v6** - Routing
- **Axios** - HTTP Client
- **Tailwind CSS** - Styling
- **React Icons** - Icon Library
- **React Hot Toast** - Notifications
- **date-fns** - Date Formatting
- **Headless UI** - Accessible UI Components

## 📁 Proje Yapısı

```
src/
├── components/          # Reusable components
│   ├── Layout.jsx      # Main layout with sidebar
│   └── ProtectedRoute.jsx
├── context/            # React Context
│   └── AuthContext.jsx # Authentication state
├── pages/              # Page components
│   ├── Login.jsx
│   ├── Dashboard.jsx
│   ├── Users.jsx
│   ├── Departments.jsx
│   └── Settings.jsx
├── utils/              # Utilities
│   └── api.js         # API client & endpoints
├── App.jsx            # Main app component
├── main.jsx           # Entry point
└── index.css          # Global styles
```

## 🎨 Özellikler

### Kimlik Doğrulama
- JWT token tabanlı authentication
- Otomatik token yenileme
- Protected routes
- Role-based access control

### Kullanıcı Yönetimi
- Kullanıcı listesi (sayfalama, arama, filtreleme)
- Kullanıcı ekleme, düzenleme, silme
- Şifre sıfırlama
- Departman atama

### Departman Yönetimi
- Departman listesi ve detayları
- Departman ekleme, düzenleme, silme
- Departman kullanıcılarını görüntüleme

### Profil Yönetimi
- Profil bilgilerini güncelleme
- Şifre değiştirme

### UI/UX
- Responsive design (mobile, tablet, desktop)
- Modern ve profesyonel tasarım
- Dark mode ready
- Smooth animations
- Toast notifications
- Loading states

## 🔒 Güvenlik

- Token'lar localStorage'da saklanır
- API istekleri Authorization header ile gönderilir
- 401 hatalarında otomatik logout
- XSS koruması
- CSRF koruması (backend tarafında)

## 🎨 Tasarım Sistemi

Proje Tailwind CSS kullanır ve özel component sınıfları içerir:

### Buttons
- `.btn` - Base button
- `.btn-primary` - Primary button
- `.btn-secondary` - Secondary button
- `.btn-danger` - Danger button
- `.btn-ghost` - Ghost button

### Forms
- `.input` - Text input
- `.form-group` - Form group container
- `.form-label` - Form label
- `.form-error` - Error message

### Cards
- `.card` - Card container
- `.card-header` - Card header
- `.card-body` - Card body

### Badges
- `.badge` - Base badge
- `.badge-success` - Success badge
- `.badge-danger` - Danger badge
- `.badge-warning` - Warning badge
- `.badge-info` - Info badge

## 📱 Responsive Breakpoints

- Mobile: < 640px
- Tablet: 640px - 1024px
- Desktop: > 1024px

## 🛠️ Geliştirme

### Build
```bash
npm run build
```

### Preview
```bash
npm run preview
```

## 🔧 API Entegrasyonu

API istekleri `/src/utils/api.js` dosyasında tanımlanmıştır. Backend sunucusu varsayılan olarak `http://localhost:5001` adresinde çalışmalıdır.

Farklı bir backend URL'i kullanmak için Vite proxy ayarlarını güncelleyin.

## 👥 Roller

1. **admin**: Tüm yetkilere sahip
2. **manager**: Kullanıcı ve departman görüntüleme, departman oluşturma
3. **user**: Sadece kendi profilini yönetebilir

