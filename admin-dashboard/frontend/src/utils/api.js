import axios from 'axios';
import toast from 'react-hot-toast';

// API base URL
const API_URL = '/api';

// Axios instance oluştur
const api = axios.create({
  baseURL: API_URL,
  headers: {
    'Content-Type': 'application/json'
  }
});

// Request interceptor - Token ekle
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Response interceptor - Hata yönetimi
api.interceptors.response.use(
  (response) => {
    return response;
  },
  (error) => {
    if (error.response) {
      const { status, data } = error.response;

      // 401 - Unauthorized
      if (status === 401) {
        // Login endpoint'i için farklı işlem
        if (!error.config.url.includes('/auth/login')) {
          localStorage.removeItem('token');
          localStorage.removeItem('user');
          window.location.href = '/login';
          toast.error('Oturum süreniz doldu. Lütfen tekrar giriş yapın.');
          return Promise.reject(error);
        }
      }

      // Diğer hatalar - sadece login dışındaki sayfalarda toast göster
      if (!error.config.url.includes('/auth/login')) {
        const message = data?.message || 'Bir hata oluştu';
        toast.error(message);
      }
    } else if (error.request) {
      toast.error('Sunucuya bağlanılamıyor. Lütfen internet bağlantınızı kontrol edin.');
    } else {
      toast.error('Bir hata oluştu');
    }

    return Promise.reject(error);
  }
);

// Auth API
export const authAPI = {
  login: (credentials) => api.post('/auth/login', credentials),
  getMe: () => api.get('/auth/me'),
  updateProfile: (data) => api.put('/auth/update-profile', data),
  changePassword: (data) => api.put('/auth/change-password', data),
};

// Users API
export const usersAPI = {
  getAll: (params) => api.get('/users', { params }),
  getById: (id) => api.get(`/users/${id}`),
  create: (data) => api.post('/users', data),
  update: (id, data) => api.put(`/users/${id}`, data),
  delete: (id) => api.delete(`/users/${id}`),
  resetPassword: (id, data) => api.put(`/users/${id}/reset-password`, data),
};

// Departments API
export const departmentsAPI = {
  getAll: (params) => api.get('/departments', { params }),
  getById: (id) => api.get(`/departments/${id}`),
  create: (data) => api.post('/departments', data),
  update: (id, data) => api.put(`/departments/${id}`, data),
  delete: (id) => api.delete(`/departments/${id}`),
  getUsers: (id) => api.get(`/departments/${id}/users`),
};

// Conversations API
export const conversationsAPI = {
  getAll: (params) => api.get('/conversations', { params }),
  getById: (id) => api.get(`/conversations/${id}`),
  updateStatus: (id, status) => api.patch(`/conversations/${id}/status`, { status }),
  getStats: () => api.get('/conversations/stats/summary'),
  sendMessage: (conversationId, message) => api.post('/conversations/send-message', {
    to: null, // Backend'de user_id'den alınacak
    message,
    conversationId
  }),
  reportWrongAssignment: (id) => api.post(`/conversations/${id}/report-wrong`),
  reassign: (id, department) => api.post(`/conversations/${id}/reassign`, { department }),
};

// Roles API
export const rolesAPI = {
  getAll: () => api.get('/roles'),
  getById: (id) => api.get(`/roles/${id}`),
  update: (id, data) => api.put(`/roles/${id}`, data),
};

// Settings API
export const settingsAPI = {
  get: () => api.get('/settings'),
  update: (data) => api.put('/settings', data),
};

export default api;

