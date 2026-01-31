import { useState, useEffect } from 'react';
import { departmentsAPI } from '../utils/api';
import { 
  FiPlus, 
  FiEdit2, 
  FiTrash2, 
  FiSearch, 
  FiX,
  FiUsers,
  FiChevronLeft,
  FiChevronRight
} from 'react-icons/fi';
import toast from 'react-hot-toast';
import { format } from 'date-fns';
import tr from 'date-fns/locale/tr';

const Departments = () => {
  const [departments, setDepartments] = useState([]);
  const [loading, setLoading] = useState(true);
  const [pagination, setPagination] = useState({ page: 1, limit: 10, total: 0, pages: 0 });
  const [search, setSearch] = useState('');
  const [filterActive, setFilterActive] = useState('');
  
  // Modal states
  const [showModal, setShowModal] = useState(false);
  const [modalMode, setModalMode] = useState('create'); // create, edit
  const [selectedDept, setSelectedDept] = useState(null);
  const [formData, setFormData] = useState({
    name: '',
    code: '',
    description: '',
    isActive: true
  });
  const [formErrors, setFormErrors] = useState({});

  // Detail modal
  const [showDetailModal, setShowDetailModal] = useState(false);
  const [departmentDetail, setDepartmentDetail] = useState(null);

  useEffect(() => {
    loadDepartments();
  }, [pagination.page, search, filterActive]);

  const loadDepartments = async () => {
    try {
      setLoading(true);
      const response = await departmentsAPI.getAll({
        page: pagination.page,
        limit: pagination.limit,
        search,
        isActive: filterActive
      });
      setDepartments(response.data.departments);
      setPagination(response.data.pagination);
    } catch (error) {
      console.error('Load departments error:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleSearch = (e) => {
    setSearch(e.target.value);
    setPagination({ ...pagination, page: 1 });
  };

  const openCreateModal = () => {
    setModalMode('create');
    setSelectedDept(null);
    setFormData({
      name: '',
      code: '',
      description: '',
      isActive: true
    });
    setFormErrors({});
    setShowModal(true);
  };

  const openEditModal = (dept) => {
    setModalMode('edit');
    setSelectedDept(dept);
    setFormData({
      name: dept.name,
      code: dept.code,
      description: dept.description || '',
      isActive: dept.isActive
    });
    setFormErrors({});
    setShowModal(true);
  };

  const closeModal = () => {
    setShowModal(false);
    setSelectedDept(null);
    setFormData({});
    setFormErrors({});
  };

  const validateForm = () => {
    const errors = {};

    if (!formData.name?.trim()) errors.name = 'Departman adı zorunludur';
    if (!formData.code?.trim()) {
      errors.code = 'Departman kodu zorunludur';
    } else if (formData.code.length < 2 || formData.code.length > 10) {
      errors.code = 'Departman kodu 2-10 karakter olmalıdır';
    }

    setFormErrors(errors);
    return Object.keys(errors).length === 0;
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    
    if (!validateForm()) return;

    try {
      if (modalMode === 'create') {
        await departmentsAPI.create(formData);
        toast.success('Departman başarıyla oluşturuldu');
      } else if (modalMode === 'edit') {
        await departmentsAPI.update(selectedDept._id, formData);
        toast.success('Departman başarıyla güncellendi');
      }
      
      closeModal();
      loadDepartments();
    } catch (error) {
      console.error('Submit error:', error);
    }
  };

  const handleDelete = async (dept) => {
    if (!window.confirm(`${dept.name} departmanını silmek istediğinize emin misiniz?`)) {
      return;
    }

    try {
      await departmentsAPI.delete(dept._id);
      toast.success('Departman başarıyla silindi');
      loadDepartments();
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
    
    if (formErrors[name]) {
      setFormErrors({ ...formErrors, [name]: '' });
    }
  };

  const openDetailModal = async (dept) => {
    try {
      const response = await departmentsAPI.getById(dept._id);
      setDepartmentDetail(response.data.department);
      setShowDetailModal(true);
    } catch (error) {
      console.error('Load department detail error:', error);
    }
  };

  return (
    <div className="p-2 space-y-6">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-secondary-900">Departman Yönetimi</h1>
          <p className="text-secondary-600 mt-1">Sistemdeki departmanları yönetin</p>
        </div>
        <button onClick={openCreateModal} className="btn btn-primary">
          <FiPlus className="w-5 h-5" />
          Yeni Departman
        </button>
      </div>

      {/* Filters */}
      <div className="card">
        <div className="card-body">
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            {/* Search */}
            <div className="md:col-span-2">
              <div className="relative">
                <div className="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none">
                  <FiSearch className="h-5 w-5 text-secondary-400" />
                </div>
                <input
                  type="text"
                  placeholder="Departman ara..."
                  value={search}
                  onChange={handleSearch}
                  className="input pl-10"
                />
              </div>
            </div>

            {/* Status Filter */}
            <select
              value={filterActive}
              onChange={(e) => {
                setFilterActive(e.target.value);
                setPagination({ ...pagination, page: 1 });
              }}
              className="input"
            >
              <option value="">Tüm Durumlar</option>
              <option value="true">Aktif</option>
              <option value="false">Pasif</option>
            </select>
          </div>
        </div>
      </div>

      {/* Grid View */}
      {loading ? (
        <div className="flex items-center justify-center h-64">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600"></div>
        </div>
      ) : departments.length === 0 ? (
        <div className="card">
          <div className="card-body text-center py-12">
            <p className="text-secondary-500">Departman bulunamadı</p>
          </div>
        </div>
      ) : (
        <>
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {departments.map((dept) => (
              <div 
                key={dept._id} 
                className="card hover:shadow-lg transition-shadow duration-200 cursor-pointer"
                onClick={() => openDetailModal(dept)}
              >
                <div className="card-body">
                  <div className="flex items-start justify-between mb-4">
                    <div className="flex-1">
                      <h3 className="text-lg font-semibold text-secondary-900 mb-1">
                        {dept.name}
                      </h3>
                      <p className="text-sm text-primary-600 font-mono font-semibold">
                        {dept.code}
                      </p>
                    </div>
                    <span className={`badge ${dept.isActive ? 'badge-success' : 'badge-danger'}`}>
                      {dept.isActive ? 'Aktif' : 'Pasif'}
                    </span>
                  </div>

                  {dept.description && (
                    <p className="text-sm text-secondary-600 mb-4 line-clamp-2">
                      {dept.description}
                    </p>
                  )}

                  <div className="flex items-center justify-between pt-4 border-t border-secondary-200">
                    <div className="flex items-center gap-2 text-secondary-600">
                      <FiUsers className="w-4 h-4" />
                      <span className="text-sm">
                        {dept.userCount || 0} Kullanıcı
                      </span>
                    </div>
                    <div className="flex items-center gap-1">
                      <button
                        onClick={(e) => {
                          e.stopPropagation();
                          openEditModal(dept);
                        }}
                        className="p-2 text-primary-600 hover:bg-primary-50 rounded-sm transition-colors"
                        title="Düzenle"
                      >
                        <FiEdit2 className="w-4 h-4" />
                      </button>
                      <button
                        onClick={(e) => {
                          e.stopPropagation();
                          handleDelete(dept);
                        }}
                        className="p-2 text-red-600 hover:bg-red-50 rounded-sm transition-colors"
                        title="Sil"
                      >
                        <FiTrash2 className="w-4 h-4" />
                      </button>
                    </div>
                  </div>
                </div>
              </div>
            ))}
          </div>

          {/* Pagination */}
          {pagination.pages > 1 && (
            <div className="card">
              <div className="card-body flex items-center justify-between">
                <p className="text-sm text-secondary-600">
                  Toplam {pagination.total} departmandan {((pagination.page - 1) * pagination.limit) + 1}-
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
            </div>
          )}
        </>
      )}

      {/* Create/Edit Modal */}
      {showModal && (
        <div className="modal-overlay" onClick={closeModal}>
          <div className="modal-content" onClick={(e) => e.stopPropagation()}>
            <div className="modal-header">
              <h2 className="text-xl font-semibold text-secondary-900">
                {modalMode === 'create' ? 'Yeni Departman Ekle' : 'Departman Düzenle'}
              </h2>
              <button onClick={closeModal} className="text-secondary-500 hover:text-secondary-700">
                <FiX className="w-6 h-6" />
              </button>
            </div>

            <form onSubmit={handleSubmit}>
              <div className="modal-body space-y-4">
                <div className="form-group">
                  <label className="form-label">Departman Adı *</label>
                  <input
                    type="text"
                    name="name"
                    value={formData.name || ''}
                    onChange={handleFormChange}
                    className={`input ${formErrors.name ? 'input-error' : ''}`}
                    placeholder="Örn: Bilgi İşlem"
                  />
                  {formErrors.name && (
                    <p className="form-error">{formErrors.name}</p>
                  )}
                </div>

                <div className="form-group">
                  <label className="form-label">Departman Kodu *</label>
                  <input
                    type="text"
                    name="code"
                    value={formData.code || ''}
                    onChange={handleFormChange}
                    className={`input ${formErrors.code ? 'input-error' : ''}`}
                    placeholder="Örn: BI"
                    maxLength={10}
                  />
                  {formErrors.code && (
                    <p className="form-error">{formErrors.code}</p>
                  )}
                  <p className="text-xs text-secondary-500 mt-1">
                    2-10 karakter arası, otomatik olarak büyük harfe çevrilir
                  </p>
                </div>

                <div className="form-group">
                  <label className="form-label">Açıklama</label>
                  <textarea
                    name="description"
                    value={formData.description || ''}
                    onChange={handleFormChange}
                    className="input"
                    rows={3}
                    placeholder="Departman hakkında açıklama..."
                  />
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
              </div>

              <div className="modal-footer">
                <button type="button" onClick={closeModal} className="btn btn-secondary">
                  İptal
                </button>
                <button type="submit" className="btn btn-primary">
                  {modalMode === 'create' ? 'Oluştur' : 'Güncelle'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* Detail Modal */}
      {showDetailModal && departmentDetail && (
        <div className="modal-overlay" onClick={() => setShowDetailModal(false)}>
          <div className="modal-content max-w-2xl" onClick={(e) => e.stopPropagation()}>
            <div className="modal-header">
              <h2 className="text-xl font-semibold text-secondary-900">
                Departman Detayı
              </h2>
              <button 
                onClick={() => setShowDetailModal(false)} 
                className="text-secondary-500 hover:text-secondary-700"
              >
                <FiX className="w-6 h-6" />
              </button>
            </div>

            <div className="modal-body space-y-6">
              <div className="flex items-start justify-between">
                <div>
                  <h3 className="text-2xl font-bold text-secondary-900">
                    {departmentDetail.name}
                  </h3>
                  <p className="text-lg text-primary-600 font-mono font-semibold mt-1">
                    {departmentDetail.code}
                  </p>
                </div>
                <span className={`badge text-base ${departmentDetail.isActive ? 'badge-success' : 'badge-danger'}`}>
                  {departmentDetail.isActive ? 'Aktif' : 'Pasif'}
                </span>
              </div>

              {departmentDetail.description && (
                <div>
                  <p className="text-sm font-medium text-secondary-600 mb-2">Açıklama</p>
                  <p className="text-secondary-900">{departmentDetail.description}</p>
                </div>
              )}

              <div className="grid grid-cols-2 gap-4">
                <div>
                  <p className="text-sm font-medium text-secondary-600 mb-1">Oluşturulma Tarihi</p>
                  <p className="text-secondary-900">
                    {format(new Date(departmentDetail.createdAt), 'dd MMMM yyyy HH:mm', { locale: tr })}
                  </p>
                </div>
                <div>
                  <p className="text-sm font-medium text-secondary-600 mb-1">Son Güncelleme</p>
                  <p className="text-secondary-900">
                    {format(new Date(departmentDetail.updatedAt), 'dd MMMM yyyy HH:mm', { locale: tr })}
                  </p>
                </div>
              </div>

              <div>
                <div className="flex items-center justify-between mb-3">
                  <p className="text-sm font-medium text-secondary-600">
                    Kullanıcılar ({departmentDetail.users?.length || 0})
                  </p>
                </div>
                {departmentDetail.users && departmentDetail.users.length > 0 ? (
                  <div className="border border-secondary-200 rounded-sm divide-y divide-secondary-200 max-h-64 overflow-y-auto">
                    {departmentDetail.users.map((user) => (
                      <div key={user._id} className="p-3 hover:bg-secondary-50 transition-colors">
                        <div className="flex items-center gap-3">
                          <div className="w-10 h-10 bg-primary-100 rounded-full flex items-center justify-center flex-shrink-0">
                            <span className="text-primary-700 font-semibold text-sm">
                              {user.firstName[0]}{user.lastName[0]}
                            </span>
                          </div>
                          <div className="flex-1 min-w-0">
                            <p className="text-sm font-medium text-secondary-900">
                              {user.firstName} {user.lastName}
                            </p>
                            <p className="text-xs text-secondary-600 truncate">
                              {user.email}
                            </p>
                          </div>
                          <div className="flex items-center gap-2">
                            <span className="badge badge-info capitalize text-xs">
                              {user.role === 'admin' ? 'Yönetici' : user.role === 'manager' ? 'Müdür' : 'Kullanıcı'}
                            </span>
                            <span className={`badge ${user.isActive ? 'badge-success' : 'badge-danger'} text-xs`}>
                              {user.isActive ? 'Aktif' : 'Pasif'}
                            </span>
                          </div>
                        </div>
                      </div>
                    ))}
                  </div>
                ) : (
                  <div className="text-center py-8 bg-secondary-50 rounded-sm">
                    <FiUsers className="w-12 h-12 text-secondary-400 mx-auto mb-2" />
                    <p className="text-secondary-500">Bu departmanda henüz kullanıcı bulunmuyor</p>
                  </div>
                )}
              </div>
            </div>

            <div className="modal-footer">
              <button 
                onClick={() => setShowDetailModal(false)} 
                className="btn btn-secondary"
              >
                Kapat
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default Departments;

