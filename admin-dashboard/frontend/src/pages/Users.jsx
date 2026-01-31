import { useState, useEffect } from 'react';
import { usersAPI, departmentsAPI } from '../utils/api';
import {
  FiPlus,
  FiEdit2,
  FiTrash2,
  FiSearch,
  FiX,
  FiKey,
  FiChevronLeft,
  FiChevronRight
} from 'react-icons/fi';
import toast from 'react-hot-toast';
import { format } from 'date-fns';
import tr from 'date-fns/locale/tr';
import { useAuth } from '../context/AuthContext';

const Users = () => {
  const { hasPermission } = useAuth();
  const [users, setUsers] = useState([]);
  const [departments, setDepartments] = useState([]);
  const [loading, setLoading] = useState(true);
  const [pagination, setPagination] = useState({ page: 1, limit: 10, total: 0, pages: 0 });
  const [search, setSearch] = useState('');
  const [filters, setFilters] = useState({ role: '', isActive: '', department: '' });

  // Modal states
  const [showModal, setShowModal] = useState(false);
  const [modalMode, setModalMode] = useState('create'); // create, edit, resetPassword
  const [selectedUser, setSelectedUser] = useState(null);
  const [formData, setFormData] = useState({
    firstName: '',
    lastName: '',
    email: '',
    password: '',
    phone: '',
    role: 'user',
    departments: [],
    isActive: true
  });
  const [formErrors, setFormErrors] = useState({});

  useEffect(() => {
    loadUsers();
    loadDepartments();
  }, [pagination.page, search, filters]);

  const loadUsers = async () => {
    try {
      setLoading(true);
      const response = await usersAPI.getAll({
        page: pagination.page,
        limit: pagination.limit,
        search,
        ...filters
      });
      setUsers(response.data.users);
      setPagination(response.data.pagination);
    } catch (error) {
      console.error('Load users error:', error);
    } finally {
      setLoading(false);
    }
  };

  const loadDepartments = async () => {
    try {
      const response = await departmentsAPI.getAll({ all: true, isActive: true });
      setDepartments(response.data.departments);
    } catch (error) {
      console.error('Load departments error:', error);
    }
  };

  const handleSearch = (e) => {
    setSearch(e.target.value);
    setPagination({ ...pagination, page: 1 });
  };

  const handleFilterChange = (key, value) => {
    setFilters({ ...filters, [key]: value });
    setPagination({ ...pagination, page: 1 });
  };

  const openCreateModal = () => {
    setModalMode('create');
    setSelectedUser(null);
    setFormData({
      firstName: '',
      lastName: '',
      email: '',
      password: '',
      phone: '',
      role: 'user',
      departments: [],
      isActive: true
    });
    setFormErrors({});
    setShowModal(true);
  };

  const openEditModal = (user) => {
    setModalMode('edit');
    setSelectedUser(user);
    setFormData({
      firstName: user.firstName,
      lastName: user.lastName,
      email: user.email,
      phone: user.phone || '',
      role: user.role,
      departments: user.departments.map(d => d._id),
      isActive: user.isActive
    });
    setFormErrors({});
    setShowModal(true);
  };

  const openResetPasswordModal = (user) => {
    console.log('Şifre sıfırlama modal açılıyor:', user);
    setModalMode('resetPassword');
    setSelectedUser(user);
    setFormData({ newPassword: '' });
    setFormErrors({});
    setShowModal(true);
  };

  const closeModal = () => {
    setShowModal(false);
    setSelectedUser(null);
    setFormData({});
    setFormErrors({});
  };

  const validateForm = () => {
    const errors = {};

    // Şifre sıfırlama modunda sadece şifre kontrolü yap
    if (modalMode === 'resetPassword') {
      if (!formData.newPassword) {
        errors.newPassword = 'Yeni şifre zorunludur';
      } else if (formData.newPassword.length < 6) {
        errors.newPassword = 'Şifre en az 6 karakter olmalıdır';
      }
      setFormErrors(errors);
      return Object.keys(errors).length === 0;
    }

    // Diğer modlar için normal validasyon
    if (!formData.firstName?.trim()) errors.firstName = 'Ad zorunludur';
    if (!formData.lastName?.trim()) errors.lastName = 'Soyad zorunludur';
    if (!formData.email?.trim()) {
      errors.email = 'E-posta zorunludur';
    } else if (!/\S+@\S+\.\S+/.test(formData.email)) {
      errors.email = 'Geçerli bir e-posta giriniz';
    }
    if (modalMode === 'create' && !formData.password) {
      errors.password = 'Şifre zorunludur';
    }
    if (modalMode === 'create' && formData.password && formData.password.length < 6) {
      errors.password = 'Şifre en az 6 karakter olmalıdır';
    }

    setFormErrors(errors);
    return Object.keys(errors).length === 0;
  };

  const handleSubmit = async (e) => {
    e.preventDefault();

    console.log('Form submit - Mode:', modalMode, 'Data:', formData);

    if (!validateForm()) return;

    try {
      if (modalMode === 'create') {
        await usersAPI.create(formData);
        toast.success('Kullanıcı başarıyla oluşturuldu');
      } else if (modalMode === 'edit') {
        await usersAPI.update(selectedUser._id, formData);
        toast.success('Kullanıcı başarıyla güncellendi');
      } else if (modalMode === 'resetPassword') {
        console.log('Şifre sıfırlama isteği gönderiliyor...', selectedUser._id, formData);
        await usersAPI.resetPassword(selectedUser._id, { newPassword: formData.newPassword });
        toast.success('Şifre başarıyla sıfırlandı');
      }

      closeModal();
      loadUsers();
    } catch (error) {
      console.error('Submit error:', error);
    }
  };

  const handleDelete = async (user) => {
    if (!window.confirm(`${user.fullName} kullanıcısını silmek istediğinize emin misiniz?`)) {
      return;
    }

    try {
      await usersAPI.delete(user._id);
      toast.success('Kullanıcı başarıyla silindi');
      loadUsers();
    } catch (error) {
      console.error('Delete error:', error);
    }
  };

  const handleFormChange = (e) => {
    const { name, value, type, checked } = e.target;
    setFormData({
      ...formData,
      [name]: type === 'checkbox' ? checked : value
    });

    // Clear error when user starts typing
    if (formErrors[name]) {
      setFormErrors({ ...formErrors, [name]: '' });
    }
  };

  const handleDepartmentChange = (deptId) => {
    const departments = formData.departments || [];
    if (departments.includes(deptId)) {
      setFormData({
        ...formData,
        departments: departments.filter(id => id !== deptId)
      });
    } else {
      setFormData({
        ...formData,
        departments: [...departments, deptId]
      });
    }
  };

  return (
    <div className="p-2 space-y-6">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-secondary-900">Kullanıcı Yönetimi</h1>
          <p className="text-secondary-600 mt-1">Sisteme kayıtlı kullanıcıları yönetin</p>
        </div>
        {hasPermission('users:manage') && (
          <button onClick={openCreateModal} className="btn btn-primary">
            <FiPlus className="w-5 h-5" />
            Yeni Kullanıcı
          </button>
        )}
      </div>

      {/* Filters */}
      <div className="card">
        <div className="card-body">
          <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
            {/* Search */}
            <div className="md:col-span-2">
              <div className="relative">
                <div className="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none">
                  <FiSearch className="h-5 w-5 text-secondary-400" />
                </div>
                <input
                  type="text"
                  placeholder="Kullanıcı ara..."
                  value={search}
                  onChange={handleSearch}
                  className="input pl-10"
                />
              </div>
            </div>

            {/* Role Filter */}
            <select
              value={filters.role}
              onChange={(e) => handleFilterChange('role', e.target.value)}
              className="input"
            >
              <option value="">Tüm Roller</option>
              <option value="admin">Yönetici</option>
              <option value="manager">Müdür</option>
              <option value="user">Kullanıcı</option>
            </select>

            {/* Status Filter */}
            <select
              value={filters.isActive}
              onChange={(e) => handleFilterChange('isActive', e.target.value)}
              className="input"
            >
              <option value="">Tüm Durumlar</option>
              <option value="true">Aktif</option>
              <option value="false">Pasif</option>
            </select>
          </div>
        </div>
      </div>

      {/* Table */}
      <div className="card">
        <div className="table-container">
          {loading ? (
            <div className="flex items-center justify-center h-64">
              <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600"></div>
            </div>
          ) : users.length === 0 ? (
            <div className="text-center py-12">
              <p className="text-secondary-500">Kullanıcı bulunamadı</p>
            </div>
          ) : (
            <table className="table">
              <thead>
                <tr>
                  <th>Kullanıcı</th>
                  <th>E-posta</th>
                  <th>Rol</th>
                  <th>Departmanlar</th>
                  <th>Durum</th>
                  <th>Kayıt Tarihi</th>
                  <th className="text-right">İşlemler</th>
                </tr>
              </thead>
              <tbody>
                {users.map((user) => (
                  <tr key={user._id}>
                    <td>
                      <div className="flex items-center gap-3">
                        <div className="w-10 h-10 bg-primary-100 rounded-full flex items-center justify-center flex-shrink-0">
                          <span className="text-primary-700 font-semibold text-sm">
                            {user.firstName[0]}{user.lastName[0]}
                          </span>
                        </div>
                        <div>
                          <p className="font-medium text-secondary-900">{user.fullName}</p>
                          {user.phone && (
                            <p className="text-xs text-secondary-600">{user.phone}</p>
                          )}
                        </div>
                      </div>
                    </td>
                    <td>{user.email}</td>
                    <td>
                      <span className="badge badge-info capitalize">
                        {user.role === 'admin' ? 'Yönetici' : user.role === 'manager' ? 'Müdür' : 'Kullanıcı'}
                      </span>
                    </td>
                    <td>
                      <div className="flex flex-wrap gap-1">
                        {user.departments?.length > 0 ? (
                          user.departments.map((dept) => (
                            <span key={dept._id} className="badge badge-secondary text-xs">
                              {dept.name}
                            </span>
                          ))
                        ) : (
                          <span className="text-xs text-secondary-500">-</span>
                        )}
                      </div>
                    </td>
                    <td>
                      <span className={`badge ${user.isActive ? 'badge-success' : 'badge-danger'}`}>
                        {user.isActive ? 'Aktif' : 'Pasif'}
                      </span>
                    </td>
                    <td className="text-sm text-secondary-600">
                      {format(new Date(user.createdAt), 'dd MMM yyyy', { locale: tr })}
                    </td>
                    <td>
                      <div className="flex items-center justify-end gap-2">
                        {hasPermission('users:manage') && (
                          <>
                            <button
                              onClick={() => openResetPasswordModal(user)}
                              className="p-2 text-yellow-600 hover:bg-yellow-50 rounded-sm transition-colors"
                              title="Şifre Sıfırla"
                            >
                              <FiKey className="w-4 h-4" />
                            </button>
                            <button
                              onClick={() => openEditModal(user)}
                              className="p-2 text-primary-600 hover:bg-primary-50 rounded-sm transition-colors"
                              title="Düzenle"
                            >
                              <FiEdit2 className="w-4 h-4" />
                            </button>
                            <button
                              onClick={() => handleDelete(user)}
                              className="p-2 text-red-600 hover:bg-red-50 rounded-sm transition-colors"
                              title="Sil"
                            >
                              <FiTrash2 className="w-4 h-4" />
                            </button>
                          </>
                        )}
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </div>

        {/* Pagination */}
        {pagination.pages > 1 && (
          <div className="px-6 py-4 border-t border-secondary-200 flex items-center justify-between">
            <p className="text-sm text-secondary-600">
              Toplam {pagination.total} kullanıcıdan {((pagination.page - 1) * pagination.limit) + 1}-
              {Math.min(pagination.page * pagination.limit, pagination.total)} arası gösteriliyor
            </p>
            <div className="flex items-center gap-2">
              <button
                onClick={() => setPagination({ ...pagination, page: pagination.page - 1 })}
                disabled={pagination.page === 1}
                className="btn btn-secondary disabled:opacity-50"
              >
                <FiChevronLeft />
              </button>
              <span className="text-sm text-secondary-700">
                Sayfa {pagination.page} / {pagination.pages}
              </span>
              <button
                onClick={() => setPagination({ ...pagination, page: pagination.page + 1 })}
                disabled={pagination.page === pagination.pages}
                className="btn btn-secondary disabled:opacity-50"
              >
                <FiChevronRight />
              </button>
            </div>
          </div>
        )}
      </div>

      {/* Modal */}
      {showModal && (
        <div className="modal-overlay" onClick={closeModal}>
          <div className="modal-content max-w-2xl" onClick={(e) => e.stopPropagation()}>
            <div className="modal-header">
              <h2 className="text-xl font-semibold text-secondary-900">
                {modalMode === 'create' ? 'Yeni Kullanıcı Ekle' :
                  modalMode === 'edit' ? 'Kullanıcı Düzenle' :
                    'Şifre Sıfırla'}
              </h2>
              <button onClick={closeModal} className="text-secondary-500 hover:text-secondary-700">
                <FiX className="w-6 h-6" />
              </button>
            </div>

            <form onSubmit={handleSubmit}>
              <div className="modal-body space-y-4">
                {modalMode === 'resetPassword' ? (
                  <div className="form-group">
                    <label className="form-label">Yeni Şifre</label>
                    <input
                      type="password"
                      name="newPassword"
                      value={formData.newPassword || ''}
                      onChange={handleFormChange}
                      className={`input ${formErrors.newPassword ? 'input-error' : ''}`}
                      placeholder="En az 6 karakter"
                    />
                    {formErrors.newPassword && (
                      <p className="form-error">{formErrors.newPassword}</p>
                    )}
                  </div>
                ) : (
                  <>
                    <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                      <div className="form-group">
                        <label className="form-label">Ad *</label>
                        <input
                          type="text"
                          name="firstName"
                          value={formData.firstName || ''}
                          onChange={handleFormChange}
                          className={`input ${formErrors.firstName ? 'input-error' : ''}`}
                        />
                        {formErrors.firstName && (
                          <p className="form-error">{formErrors.firstName}</p>
                        )}
                      </div>

                      <div className="form-group">
                        <label className="form-label">Soyad *</label>
                        <input
                          type="text"
                          name="lastName"
                          value={formData.lastName || ''}
                          onChange={handleFormChange}
                          className={`input ${formErrors.lastName ? 'input-error' : ''}`}
                        />
                        {formErrors.lastName && (
                          <p className="form-error">{formErrors.lastName}</p>
                        )}
                      </div>
                    </div>

                    <div className="form-group">
                      <label className="form-label">E-posta *</label>
                      <input
                        type="email"
                        name="email"
                        value={formData.email || ''}
                        onChange={handleFormChange}
                        className={`input ${formErrors.email ? 'input-error' : ''}`}
                      />
                      {formErrors.email && (
                        <p className="form-error">{formErrors.email}</p>
                      )}
                    </div>

                    {modalMode === 'create' && (
                      <div className="form-group">
                        <label className="form-label">Şifre *</label>
                        <input
                          type="password"
                          name="password"
                          value={formData.password || ''}
                          onChange={handleFormChange}
                          className={`input ${formErrors.password ? 'input-error' : ''}`}
                          placeholder="En az 6 karakter"
                        />
                        {formErrors.password && (
                          <p className="form-error">{formErrors.password}</p>
                        )}
                      </div>
                    )}

                    <div className="form-group">
                      <label className="form-label">Telefon</label>
                      <input
                        type="tel"
                        name="phone"
                        value={formData.phone || ''}
                        onChange={handleFormChange}
                        className="input"
                      />
                    </div>

                    <div className="form-group">
                      <label className="form-label">Rol *</label>
                      <select
                        name="role"
                        value={formData.role || 'user'}
                        onChange={handleFormChange}
                        className="input"
                      >
                        <option value="user">Kullanıcı</option>
                        <option value="manager">Müdür</option>
                        <option value="admin">Yönetici</option>
                      </select>
                    </div>

                    <div className="form-group">
                      <label className="form-label">Departmanlar</label>
                      <div className="border border-secondary-300 rounded-sm p-4 max-h-40 overflow-y-auto space-y-2">
                        {departments.map((dept) => (
                          <label key={dept._id} className="flex items-center gap-2 cursor-pointer">
                            <input
                              type="checkbox"
                              checked={formData.departments?.includes(dept._id) || false}
                              onChange={() => handleDepartmentChange(dept._id)}
                              className="w-4 h-4 text-primary-600 rounded focus:ring-primary-500"
                            />
                            <span className="text-sm text-secondary-900">{dept.name}</span>
                          </label>
                        ))}
                      </div>
                    </div>

                    <div className="form-group">
                      <label className="flex items-center gap-2 cursor-pointer">
                        <input
                          type="checkbox"
                          name="isActive"
                          checked={formData.isActive || false}
                          onChange={handleFormChange}
                          className="w-4 h-4 text-primary-600 rounded focus:ring-primary-500"
                        />
                        <span className="text-sm font-medium text-secondary-700">Aktif</span>
                      </label>
                    </div>
                  </>
                )}
              </div>

              <div className="modal-footer">
                <button type="button" onClick={closeModal} className="btn btn-secondary">
                  İptal
                </button>
                <button type="submit" className="btn btn-primary">
                  {modalMode === 'create' ? 'Oluştur' : modalMode === 'edit' ? 'Güncelle' : 'Şifre Sıfırla'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
};

export default Users;

