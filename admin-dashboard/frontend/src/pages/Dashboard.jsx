import { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { usersAPI, departmentsAPI, conversationsAPI } from '../utils/api';
import { FiUsers, FiBriefcase, FiActivity, FiTrendingUp, FiMessageSquare, FiCheckCircle, FiClock, FiAlertCircle } from 'react-icons/fi';
import { format } from 'date-fns';
import tr from 'date-fns/locale/tr';

const Dashboard = () => {
  const { user } = useAuth();
  const [stats, setStats] = useState({
    totalUsers: 0,
    activeUsers: 0,
    totalDepartments: 0,
    activeDepartments: 0
  });
  const [conversationStats, setConversationStats] = useState({
    toplamKonusma: 0,
    aktifKonusma: 0,
    islemdeKonusma: 0,
    cozulmusKonusma: 0,
    mesajTipleri: {},
    departmanlar: {}
  });
  const [recentUsers, setRecentUsers] = useState([]);
  const [recentConversations, setRecentConversations] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadData();
  }, [user?.role]);

  const loadData = async () => {
    try {
      setLoading(true);

      if (user?.role === 'admin' || user?.role === 'manager') {
        // Admin ve Manager için kullanıcı ve departman istatistikleri
        const [usersResponse, departmentsResponse] = await Promise.all([
          usersAPI.getAll({ page: 1, limit: 5 }),
          departmentsAPI.getAll({ all: true })
        ]);

        const allUsers = await usersAPI.getAll({ page: 1, limit: 100 });

        setStats({
          totalUsers: allUsers.data.pagination.total,
          activeUsers: allUsers.data.users.filter(u => u.isActive).length,
          totalDepartments: departmentsResponse.data.departments.length,
          activeDepartments: departmentsResponse.data.departments.filter(d => d.isActive).length
        });

        setRecentUsers(usersResponse.data.users);
      }

      // Tüm roller için konuşma istatistikleri
      const [conversationsResponse, statsResponse] = await Promise.all([
        conversationsAPI.getAll({ limit: 5 }),
        conversationsAPI.getStats()
      ]);

      setRecentConversations(conversationsResponse.data.conversations);
      setConversationStats(statsResponse.data.stats);

    } catch (error) {
      console.error('Dashboard data load error:', error);
    } finally {
      setLoading(false);
    }
  };

  // Admin ve Manager için kullanıcı kartları
  const statCards = user?.role === 'admin' || user?.role === 'manager' ? [
    {
      title: 'Toplam Kullanıcı',
      value: stats.totalUsers,
      icon: FiUsers,
      color: 'primary',
      bgColor: 'bg-primary-50',
      iconColor: 'text-primary-600',
      link: '/users'
    },
    {
      title: 'Aktif Kullanıcı',
      value: stats.activeUsers,
      icon: FiActivity,
      color: 'green',
      bgColor: 'bg-green-50',
      iconColor: 'text-green-600',
      link: '/users'
    },
    {
      title: 'Toplam Departman',
      value: stats.totalDepartments,
      icon: FiBriefcase,
      color: 'purple',
      bgColor: 'bg-purple-50',
      iconColor: 'text-purple-600',
      link: '/departments'
    },
    {
      title: 'Aktif Departman',
      value: stats.activeDepartments,
      icon: FiTrendingUp,
      color: 'blue',
      bgColor: 'bg-blue-50',
      iconColor: 'text-blue-600',
      link: '/departments'
    }
  ] : [];

  // Tüm roller için konuşma kartları
  const conversationCards = [
    {
      title: 'Toplam Konuşma',
      value: conversationStats.toplamKonusma,
      icon: FiMessageSquare,
      bgColor: 'bg-blue-50',
      iconColor: 'text-blue-600',
      link: '/conversations'
    },
    {
      title: 'Aktif Konuşma',
      value: conversationStats.aktifKonusma,
      icon: FiClock,
      bgColor: 'bg-yellow-50',
      iconColor: 'text-yellow-600',
      link: '/conversations'
    },
    {
      title: 'İşlemde',
      value: conversationStats.islemdeKonusma,
      icon: FiClock,
      bgColor: 'bg-yellow-50',
      iconColor: 'text-yellow-600',
      link: '/conversations'
    },
    {
      title: 'Çözülmüş',
      value: conversationStats.cozulmusKonusma,
      icon: FiCheckCircle,
      bgColor: 'bg-purple-50',
      iconColor: 'text-purple-600',
      link: '/conversations'
    }
  ];

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600"></div>
      </div>
    );
  }

  return (
    <div className="p-2 space-y-6">
      {/* Welcome Section */}
      <div className="bg-gradient-to-r from-primary-600 to-primary-700 rounded-sm shadow-lg p-8 text-white">
        <h1 className="text-3xl font-bold mb-2">
          Hoş Geldiniz, {user?.firstName}!
        </h1>
        <p className="text-primary-100">
          Belediye İletişim Merkezine Hoş Geldiniz.
        </p>
      </div>

      {/* Stats Grid - Admin/Manager için */}
      {statCards.length > 0 && (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
          {statCards.map((stat, index) => {
            const Icon = stat.icon;
            return (
              <Link
                key={index}
                to={stat.link}
                className="card hover:shadow-lg transition-shadow duration-200"
              >
                <div className="card-body p-6">
                  <div className="flex items-center justify-between mb-4">
                    <div className={`${stat.bgColor} w-12 h-12 rounded-sm flex items-center justify-center`}>
                      <Icon className={`w-6 h-6 ${stat.iconColor}`} />
                    </div>
                  </div>
                  <p className="text-secondary-600 text-sm font-medium mb-1">
                    {stat.title}
                  </p>
                  <p className="text-3xl font-bold text-secondary-900">
                    {stat.value}
                  </p>
                </div>
              </Link>
            );
          })}
        </div>
      )}

      {/* Konuşma İstatistikleri - Tüm Roller için */}
      <div>
        <h2 className="text-xl font-semibold text-secondary-900 mb-4">Konuşma İstatistikleri</h2>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
          {conversationCards.map((stat, index) => {
            const Icon = stat.icon;
            return (
              <Link
                key={index}
                to={stat.link}
                className="card hover:shadow-lg transition-shadow duration-200"
              >
                <div className="card-body p-6">
                  <div className="flex items-center justify-between mb-4">
                    <div className={`${stat.bgColor} w-12 h-12 rounded-sm flex items-center justify-center`}>
                      <Icon className={`w-6 h-6 ${stat.iconColor}`} />
                    </div>
                  </div>
                  <p className="text-secondary-600 text-sm font-medium mb-1">
                    {stat.title}
                  </p>
                  <p className="text-3xl font-bold text-secondary-900">
                    {stat.value}
                  </p>
                </div>
              </Link>
            );
          })}
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Recent Users - Sadece Admin/Manager için */}
        {(user?.role === 'admin' || user?.role === 'manager') && (
          <div className="card">
            <div className="card-header flex items-center justify-between">
              <h2 className="text-lg font-semibold text-secondary-900">
                Son Eklenen Kullanıcılar
              </h2>
              <Link to="/users" className="text-sm text-primary-600 hover:text-primary-700 font-medium">
                Tümünü Gör
              </Link>
            </div>
            <div className="card-body p-0">
              <div className="divide-y divide-secondary-200">
                {recentUsers.length === 0 ? (
                  <div className="p-6 text-center text-secondary-500">
                    Henüz kullanıcı bulunmuyor
                  </div>
                ) : (
                  recentUsers.map((user) => (
                    <div key={user._id} className="p-4 hover:bg-secondary-50 transition-colors">
                      <div className="flex items-center gap-4">
                        <div className="w-10 h-10 bg-primary-100 rounded-full flex items-center justify-center flex-shrink-0">
                          <span className="text-primary-700 font-semibold text-sm">
                            {user.firstName?.[0] || ''}{user.lastName?.[0] || ''}
                          </span>
                        </div>
                        <div className="flex-1 min-w-0">
                          <p className="text-sm font-medium text-secondary-900 truncate">
                            {user.fullName}
                          </p>
                          <p className="text-xs text-secondary-600 truncate">
                            {user.email}
                          </p>
                        </div>
                        <div className="flex-shrink-0">
                          <span className={`badge ${user.isActive ? 'badge-success' : 'badge-danger'}`}>
                            {user.isActive ? 'Aktif' : 'Pasif'}
                          </span>
                        </div>
                      </div>
                    </div>
                  ))
                )}
              </div>
            </div>
          </div>
        )}

        {/* Recent Conversations - Tüm Roller için */}
        <div className="card">
          <div className="card-header flex items-center justify-between">
            <h2 className="text-lg font-semibold text-secondary-900">
              Son Konuşmalar
            </h2>
            <Link to="/conversations" className="text-sm text-primary-600 hover:text-primary-700 font-medium">
              Tümünü Gör
            </Link>
          </div>
          <div className="card-body p-0">
            <div className="divide-y divide-secondary-200">
              {recentConversations.length === 0 ? (
                <div className="p-6 text-center text-secondary-500">
                  Henüz konuşma bulunmuyor
                </div>
              ) : (
                recentConversations.map((conv) => (
                  <Link
                    key={conv._id}
                    to="/conversations"
                    className="block p-4 hover:bg-secondary-50 transition-colors"
                  >
                    <div className="flex items-center gap-4">
                      <div className="w-10 h-10 bg-blue-100 rounded-full flex items-center justify-center flex-shrink-0">
                        <FiMessageSquare className="w-5 h-5 text-blue-600" />
                      </div>
                      <div className="flex-1 min-w-0">
                        <p className="text-sm font-medium text-secondary-900 truncate">
                          {conv.user_id}
                        </p>
                        <p className="text-xs text-secondary-600 truncate">
                          {conv.lastMessage}
                        </p>
                      </div>
                      <div className="flex-shrink-0">
                        <span className="badge badge-info text-xs">
                          {conv.department}
                        </span>
                      </div>
                    </div>
                  </Link>
                ))
              )}
            </div>
          </div>
        </div>

        {/* User Info Card */}
        <div className="card">
          <div className="card-header">
            <h2 className="text-lg font-semibold text-secondary-900">
              Profil Bilgilerim
            </h2>
          </div>
          <div className="card-body space-y-4">
            <div className="flex items-center gap-4 pb-4 border-b border-secondary-200">
              <div className="w-16 h-16 bg-primary-100 rounded-full flex items-center justify-center">
                <span className="text-primary-700 font-bold text-xl">
                  {user?.firstName?.[0] || ''}{user?.lastName?.[0] || ''}
                </span>
              </div>
              <div>
                <h3 className="text-lg font-semibold text-secondary-900">
                  {user?.fullName}
                </h3>
                <p className="text-sm text-secondary-600 capitalize">
                  {user?.role === 'admin' ? 'Yönetici' : user?.role === 'manager' ? 'Müdür' : 'Kullanıcı'}
                </p>
              </div>
            </div>

            <div className="space-y-3">
              <div>
                <p className="text-xs font-medium text-secondary-600 mb-1">E-posta</p>
                <p className="text-sm text-secondary-900">{user?.email}</p>
              </div>

              {user?.phone && (
                <div>
                  <p className="text-xs font-medium text-secondary-600 mb-1">Telefon</p>
                  <p className="text-sm text-secondary-900">{user?.phone}</p>
                </div>
              )}

              <div>
                <p className="text-xs font-medium text-secondary-600 mb-1">Departmanlar</p>
                <div className="flex flex-wrap gap-2 mt-1">
                  {user?.departments?.length > 0 ? (
                    user.departments.map((dept) => (
                      <span key={dept._id} className="badge badge-info">
                        {dept.name}
                      </span>
                    ))
                  ) : (
                    <span className="text-sm text-secondary-500">
                      Henüz departman atanmamış
                    </span>
                  )}
                </div>
              </div>

              {user?.lastLogin && (
                <div>
                  <p className="text-xs font-medium text-secondary-600 mb-1">Son Giriş</p>
                  <p className="text-sm text-secondary-900">
                    {format(new Date(user.lastLogin), "dd MMMM yyyy HH:mm", { locale: tr })}
                  </p>
                </div>
              )}
            </div>

            <div className="pt-4">
              <Link to="/settings" className="btn btn-secondary w-full">
                Profili Düzenle
              </Link>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default Dashboard;

