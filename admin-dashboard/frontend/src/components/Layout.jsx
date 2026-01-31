import { useState } from 'react';
import { Link, useLocation, useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import {
  FiHome,
  FiUsers,
  FiBriefcase,
  FiMessageSquare,
  FiSettings,
  FiLogOut,
  FiMenu,
  FiX,
  FiUser,
  FiShield
} from 'react-icons/fi';

const Layout = ({ children }) => {
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const [profileOpen, setProfileOpen] = useState(false);
  const { user, logout, hasPermission } = useAuth();
  const location = useLocation();
  const navigate = useNavigate();

  const navigation = [
    { name: 'Dashboard', href: '/', icon: FiHome, permission: 'dashboard:view' },
    { name: 'Konuşmalar', href: '/conversations', icon: FiMessageSquare, permission: 'conversations:manage' },
    { name: 'Kullanıcılar', href: '/users', icon: FiUsers, permission: 'users:read' },
    { name: 'Departmanlar', href: '/departments', icon: FiBriefcase, permission: 'departments:manage' },
    { name: 'Yetki Yönetimi', href: '/roles', icon: FiShield, permission: 'roles:manage' },
    { name: 'Sistem Tanımları', href: '/settings', icon: FiSettings, permission: 'settings:manage' },
  ];

  const handleLogout = () => {
    logout();
    navigate('/login');
  };

  const isActive = (path) => {
    return location.pathname === path;
  };

  return (
    <div className="min-h-screen bg-secondary-50">
      {/* Mobile Sidebar Overlay */}
      {sidebarOpen && (
        <div
          className="fixed inset-0 bg-black bg-opacity-50 z-40 lg:hidden"
          onClick={() => setSidebarOpen(false)}
        />
      )}

      {/* Sidebar */}
      <aside className={`
        fixed top-0 left-0 z-50 h-full w-64 bg-white border-r border-secondary-200 
        transform transition-transform duration-300 ease-in-out
        lg:translate-x-0
        ${sidebarOpen ? 'translate-x-0' : '-translate-x-full'}
      `}>
        <div className="flex flex-col h-full">
          {/* Logo */}
          <div className="flex items-center justify-between h-16 px-6 border-b border-secondary-200">
            <div className="flex items-center gap-3">
              <div className="w-8 h-8 bg-primary-600 rounded-sm flex items-center justify-center">
                <span className="text-white font-bold text-lg">AI</span>
              </div>
              <h1 className="text-lg font-bold text-secondary-900">İletişim Merkezi</h1>
            </div>
            <button
              onClick={() => setSidebarOpen(false)}
              className="lg:hidden text-secondary-500 hover:text-secondary-700"
            >
              <FiX className="w-6 h-6" />
            </button>
          </div>

          {/* Navigation */}
          <nav className="flex-1 px-4 py-6 space-y-1 overflow-y-auto">
            {navigation.map((item) => {
              // Yetki kontrolü
              if (item.permission && !hasPermission(item.permission)) {
                return null;
              }

              const active = isActive(item.href);
              const Icon = item.icon;

              return (
                <Link
                  key={item.name}
                  to={item.href}
                  onClick={() => setSidebarOpen(false)}
                  className={`
                    flex items-center gap-3 px-4 py-3 rounded-sm transition-all duration-200
                    ${active
                      ? 'bg-primary-50 text-primary-700 font-semibold'
                      : 'text-secondary-700 hover:bg-secondary-100'
                    }
                  `}
                >
                  <Icon className={`w-5 h-5 ${active ? 'text-primary-600' : 'text-secondary-500'}`} />
                  <span>{item.name}</span>
                </Link>
              );
            })}
          </nav>

          {/* User Info */}
          <div className="p-4 border-t border-secondary-200">
            <div className="flex items-center gap-3 px-4 py-3 rounded-sm bg-secondary-50">
              <div className="w-10 h-10 bg-primary-100 rounded-full flex items-center justify-center">
                <FiUser className="w-5 h-5 text-primary-600" />
              </div>
              <div className="flex-1 min-w-0">
                <p className="text-sm font-semibold text-secondary-900 truncate">
                  {user?.fullName}
                </p>
                <p className="text-xs text-secondary-600 truncate">
                  {user?.email}
                </p>
              </div>
            </div>
          </div>
        </div>
      </aside>

      {/* Main Content */}
      <div className="lg:pl-64">
        {/* Header */}
        <header className="sticky top-0 z-30 bg-white border-b border-secondary-200 h-16">
          <div className="flex items-center justify-between h-full px-4 lg:px-8">
            {/* Mobile Menu Button */}
            <button
              onClick={() => setSidebarOpen(true)}
              className="lg:hidden text-secondary-700 hover:text-secondary-900"
            >
              <FiMenu className="w-6 h-6" />
            </button>

            {/* Breadcrumb - Sayfa içinde zaten başlık olduğu için masaüstünde gizli Tutuyoruz */}
            <div className="hidden">
              <h2 className="text-xl font-semibold text-secondary-900">
                {navigation.find(item => item.href === location.pathname)?.name || 'Dashboard'}
              </h2>
            </div>

            {/* User Menu */}
            <div className="flex items-center gap-4 ml-auto">
              <div className="relative">
                <button
                  onClick={() => setProfileOpen(!profileOpen)}
                  className="flex items-center gap-3 px-3 py-2 rounded-sm hover:bg-secondary-100 transition-colors"
                >
                  <div className="text-right hidden sm:block">
                    <p className="text-sm font-medium text-secondary-900">{user?.fullName}</p>
                    <p className="text-xs text-secondary-600 capitalize">{user?.role}</p>
                  </div>
                  <div className="w-9 h-9 bg-primary-100 rounded-full flex items-center justify-center">
                    <FiUser className="w-5 h-5 text-primary-600" />
                  </div>
                </button>

                {/* Dropdown */}
                {profileOpen && (
                  <>
                    <div
                      className="fixed inset-0 z-10"
                      onClick={() => setProfileOpen(false)}
                    />
                    <div className="absolute right-0 mt-2 w-56 bg-white rounded-sm shadow-lg border border-secondary-200 z-20 animate-fadeIn">
                      <div className="px-4 py-3 border-b border-secondary-200">
                        <p className="text-sm font-medium text-secondary-900">{user?.fullName}</p>
                        <p className="text-xs text-secondary-600 mt-0.5">{user?.email}</p>
                      </div>
                      <div className="py-2">
                        <Link
                          to="/settings"
                          onClick={() => setProfileOpen(false)}
                          className="flex items-center gap-3 px-4 py-2 text-sm text-secondary-700 hover:bg-secondary-50"
                        >
                          <FiSettings className="w-4 h-4" />
                          Ayarlar
                        </Link>
                        <button
                          onClick={handleLogout}
                          className="w-full flex items-center gap-3 px-4 py-2 text-sm text-red-600 hover:bg-red-50"
                        >
                          <FiLogOut className="w-4 h-4" />
                          Çıkış Yap
                        </button>
                      </div>
                    </div>
                  </>
                )}
              </div>
            </div>
          </div>
        </header>

        {/* Page Content */}
        <main className="p-0 lg:p-2">
          {children}
        </main>
      </div>
    </div>
  );
};

export default Layout;

