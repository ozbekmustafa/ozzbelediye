import { useState, useEffect, useRef } from 'react';
import { conversationsAPI, departmentsAPI } from '../utils/api';
import { useAuth } from '../context/AuthContext';
import {
  FiMessageSquare,
  FiUser,
  FiSearch,
  FiFilter,
  FiX,
  FiCheckCircle,
  FiClock,
  FiAlertCircle,
  FiImage,
  FiMapPin,
  FiRefreshCw,
  FiSend,
  FiMoreVertical,
  FiAlertTriangle,
  FiArrowRightCircle
} from 'react-icons/fi';

import toast from 'react-hot-toast';
import { format } from 'date-fns';
import tr from 'date-fns/locale/tr';

const Conversations = () => {
  const { user } = useAuth();
  const [conversations, setConversations] = useState([]);
  const [filteredConversations, setFilteredConversations] = useState([]);
  const [selectedConversation, setSelectedConversation] = useState(null);
  const [loading, setLoading] = useState(true);
  const [detailLoading, setDetailLoading] = useState(false);
  const [search, setSearch] = useState('');
  const [statusFilter, setStatusFilter] = useState('');
  const [isMobile, setIsMobile] = useState(window.innerWidth <= 1024);
  const [showImageModal, setShowImageModal] = useState(false);
  const [selectedImage, setSelectedImage] = useState(null);
  const [messageText, setMessageText] = useState('');
  const [sendingMessage, setSendingMessage] = useState(false);
  const [showStatusMenu, setShowStatusMenu] = useState(false);
  const [showReassignModal, setShowReassignModal] = useState(false);
  const [showReportModal, setShowReportModal] = useState(false);
  const [departments, setDepartments] = useState([]);
  const [targetDepartment, setTargetDepartment] = useState('');
  const messagesEndRef = useRef(null);

  useEffect(() => {
    const handleResize = () => setIsMobile(window.innerWidth <= 1024);
    window.addEventListener('resize', handleResize);
    return () => window.removeEventListener('resize', handleResize);
  }, []);

  useEffect(() => {
    loadConversations();
    if (user?.role === 'admin') {
      loadDepartments();
    }
  }, [user]);

  useEffect(() => {
    filterConversations();
  }, [conversations, search, statusFilter]);

  useEffect(() => {
    if (messagesEndRef.current) {
      messagesEndRef.current.scrollIntoView({ behavior: 'smooth' });
    }
  }, [selectedConversation]);

  const loadConversations = async () => {
    try {
      setLoading(true);
      const response = await conversationsAPI.getAll();
      setConversations(response.data.conversations);
    } catch (error) {
      console.error('Konuşmalar yüklenirken hata:', error);
      toast.error('Konuşmalar yüklenemedi');
    } finally {
      setLoading(false);
    }
  };

  const loadDepartments = async () => {
    try {
      console.log('Departmanlar yükleniyor...');
      // all: 'true' olarak string gönderiyoruz
      const response = await departmentsAPI.getAll({ all: 'true' });
      console.log('Departmanlar yanıtı:', response.data);

      const activeDepts = response.data.departments.filter(d => d.isActive);
      console.log('Aktif departmanlar:', activeDepts);

      setDepartments(activeDepts);
      return activeDepts;
    } catch (error) {
      console.error('Departmanlar yüklenirken hata:', error);
      toast.error('Departman listesi yüklenemedi');
      return [];
    }
  };

  const handleOpenReassignModal = async () => {
    if (departments.length === 0) {
      const depts = await loadDepartments();
      if (depts.length === 0) {
        toast.error('Aktif departman bulunamadı');
        // Yine de modalı açalım, belki kullanıcı görür
      }
    }
    setShowReassignModal(true);
  };


  const filterConversations = () => {
    let filtered = [...conversations];

    if (search.trim()) {
      const searchLower = search.toLowerCase();
      filtered = filtered.filter(c =>
        c.user_id.toLowerCase().includes(searchLower) ||
        c.lastMessage.toLowerCase().includes(searchLower) ||
        c.department.toLowerCase().includes(searchLower)
      );
    }

    if (statusFilter) {
      filtered = filtered.filter(c => c.status === statusFilter);
    }

    setFilteredConversations(filtered);
  };

  const loadConversationDetail = async (conversationId) => {
    try {
      setDetailLoading(true);
      const response = await conversationsAPI.getById(conversationId);
      setSelectedConversation(response.data.conversation);
    } catch (error) {
      console.error('Konuşma detayı yüklenirken hata:', error);
      toast.error('Konuşma detayı yüklenemedi');
    } finally {
      setDetailLoading(false);
    }
  };

  const handleConversationClick = (conversation) => {
    loadConversationDetail(conversation._id);
  };

  const handleStatusChange = async (status) => {
    if (!selectedConversation) return;

    try {
      await conversationsAPI.updateStatus(selectedConversation._id, status);
      toast.success('Durum başarıyla güncellendi');

      // Listeyi ve detayı yenile
      await loadConversations();
      await loadConversationDetail(selectedConversation._id);
    } catch (error) {
      console.error('Durum güncelleme hatası:', error);
    }
  };

  const handleReportWrongAssignment = () => {
    if (!selectedConversation) return;
    setShowStatusMenu(false);
    setShowReportModal(true);
  };

  const confirmReportWrongAssignment = async () => {
    try {
      await conversationsAPI.reportWrongAssignment(selectedConversation._id);
      toast.success('Hatalı atama bildirildi');
      setShowReportModal(false);

      // Listeyi ve detayı yenile
      await loadConversations();
      await loadConversationDetail(selectedConversation._id);
    } catch (error) {
      console.error('Hatalı atama bildirme hatası:', error);
      toast.error('İşlem başarısız oldu');
    }
  };

  const handleReassign = async () => {
    if (!selectedConversation || !targetDepartment) return;

    try {
      await conversationsAPI.reassign(selectedConversation._id, targetDepartment);
      toast.success('Departman yeniden atandı');
      setShowReassignModal(false);
      setTargetDepartment('');

      // Listeyi ve detayı yenile
      await loadConversations();
      await loadConversationDetail(selectedConversation._id);
    } catch (error) {
      console.error('Yeniden atama hatası:', error);
    }
  };

  const handleSendMessage = async () => {
    if (!messageText.trim() || !selectedConversation) return;

    try {
      setSendingMessage(true);

      // Mesajı optimistically UI'a ekle
      const newMessage = {
        text: messageText,
        kimden: 'sistem',
        timestamp: new Date().toISOString()
      };

      setSelectedConversation(prev => ({
        ...prev,
        messages: [...prev.messages, newMessage]
      }));

      const messageToSend = messageText;
      setMessageText('');

      // Backend'e gönder
      await conversationsAPI.sendMessage(selectedConversation._id, messageToSend);

      toast.success('Mesaj başarıyla gönderildi');
    } catch (error) {
      console.error('Mesaj gönderme hatası:', error);
      toast.error('Mesaj gönderilemedi');

      // Hata durumunda mesajı geri al
      setSelectedConversation(prev => ({
        ...prev,
        messages: prev.messages.slice(0, -1)
      }));
      setMessageText(messageText);
    } finally {
      setSendingMessage(false);
    }
  };

  const handleKeyPress = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSendMessage();
    }
  };

  const getStatusInfo = (status) => {
    const statuses = {
      active: { label: 'Aktif', color: 'bg-blue-100 text-blue-700', icon: FiClock },
      in_progress: { label: 'İşlemde', color: 'bg-yellow-100 text-yellow-700', icon: FiAlertCircle },
      solved: { label: 'Çözüldü', color: 'bg-green-100 text-green-700', icon: FiCheckCircle },
      ai_resolved: { label: 'AI Yanıtladı', color: 'bg-gray-100 text-gray-700', icon: FiCheckCircle },
      wrong_assignment: { label: 'Hatalı Atama', color: 'bg-red-100 text-red-700', icon: FiAlertTriangle }
    };
    return statuses[status] || statuses.active;
  };

  const getMessageTypeColor = (type) => {
    const types = {
      'şikayet': 'bg-red-100 text-red-700',
      'talep': 'bg-blue-100 text-blue-700',
      'bilgi isteme': 'bg-green-100 text-green-700',
      'öneri': 'bg-purple-100 text-purple-700'
    };
    return types[type] || 'bg-secondary-100 text-secondary-700';
  };

  const formatCoordinateMessage = (text) => {
    const coordRegex = /Enlem: ([\d.]+), Boylam: ([\d.]+)/;
    const match = text.match(coordRegex);

    if (match) {
      const [_, lat, lng] = match;
      return (
        <div className="space-y-2">
          <div className="flex items-center gap-2">
            <FiMapPin className="w-4 h-4" />
            <span className="text-sm font-medium">Konum paylaşıldı</span>
          </div>
          <a
            href={`https://www.google.com/maps?q=${lat},${lng}`}
            target="_blank"
            rel="noopener noreferrer"
            className="inline-flex items-center gap-1.5 text-sm hover:underline"
          >
            <FiMapPin className="w-3.5 h-3.5" />
            Haritada Görüntüle
          </a>
        </div>
      );
    }
    return text;
  };

  return (
    <div className="h-[calc(100vh-65px)] lg:h-[calc(100vh-80px)] flex gap-2">
      {/* Sol Panel - Konuşma Listesi */}
      <div className={`${isMobile && selectedConversation ? 'hidden' : 'block'} ${isMobile ? 'w-full' : 'w-1/3'} flex flex-col`}>
        {/* Konuşma Listesi */}
        <div className="card flex-1 overflow-hidden">
          {/* Header - Arama ve Filtreler */}
          <div className="px-4 py-3 border-b border-secondary-200 bg-white">
            <div className="flex items-center justify-between mb-3">
              <h2 className="text-lg font-semibold text-secondary-900">Konuşmalar</h2>
              <button
                onClick={loadConversations}
                className="p-2 hover:bg-secondary-100 rounded-sm transition-colors"
                title="Yenile"
              >
                <FiRefreshCw className="w-5 h-5 text-secondary-600" />
              </button>
            </div>

            {/* Kompakt Filtreler */}
            <div className="space-y-2">
              <div className="relative">
                <FiSearch className="absolute left-3 top-1/2 -translate-y-1/2 text-secondary-400 w-4 h-4" />
                <input
                  type="text"
                  placeholder="Ara..."
                  value={search}
                  onChange={(e) => setSearch(e.target.value)}
                  className="w-full pl-9 pr-3 py-2 text-sm border border-secondary-300 rounded-sm focus:outline-none focus:ring-2 focus:ring-primary-500 focus:border-transparent"
                />
              </div>

              <div className="flex gap-2">
                <select
                  value={statusFilter}
                  onChange={(e) => setStatusFilter(e.target.value)}
                  className="flex-1 px-3 py-2 text-sm border border-secondary-300 rounded-sm focus:outline-none focus:ring-2 focus:ring-primary-500 focus:border-transparent"
                >
                  <option value="">Tüm Durumlar</option>
                  <option value="active">Aktif</option>
                  <option value="in_progress">İşlemde</option>
                  <option value="solved">Çözüldü</option>
                  <option value="ai_resolved">AI Yanıtladı</option>
                  <option value="wrong_assignment">Hatalı Atama</option>
                </select>

                {(search || statusFilter) && (
                  <button
                    onClick={() => {
                      setSearch('');
                      setStatusFilter('');
                    }}
                    className="px-3 py-2 text-sm text-secondary-600 hover:bg-secondary-100 rounded-sm transition-colors flex items-center gap-1"
                    title="Filtreleri Temizle"
                  >
                    <FiX className="w-4 h-4" />
                  </button>
                )}
              </div>
            </div>
          </div>
          <div className="h-full overflow-y-auto">
            {loading ? (
              <div className="flex items-center justify-center h-64">
                <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600"></div>
              </div>
            ) : filteredConversations.length === 0 ? (
              <div className="flex flex-col items-center justify-center h-64 text-center p-6">
                <FiMessageSquare className="w-16 h-16 text-secondary-300 mb-4" />
                <p className="text-secondary-600">Konuşma bulunamadı</p>
              </div>
            ) : (
              <div className="divide-y divide-secondary-200">
                {filteredConversations.map((conv) => {
                  const statusInfo = getStatusInfo(conv.status);
                  const StatusIcon = statusInfo.icon;

                  return (
                    <div
                      key={conv._id}
                      onClick={() => handleConversationClick(conv)}
                      className={`p-4 cursor-pointer transition-colors duration-150 ${selectedConversation?._id === conv._id
                        ? 'bg-primary-50 border-l-4 border-primary-600'
                        : 'hover:bg-secondary-50'
                        }`}
                    >
                      <div className="flex items-start gap-3">
                        <div className="w-12 h-12 bg-primary-100 rounded-full flex items-center justify-center flex-shrink-0">
                          <FiUser className="w-6 h-6 text-primary-600" />
                        </div>
                        <div className="flex-1 min-w-0">
                          <div className="flex items-center justify-between mb-1">
                            <p className="font-semibold text-secondary-900 truncate">
                              {conv.user_id}
                            </p>
                            <span className="text-xs text-secondary-500 flex-shrink-0 ml-2">
                              {format(new Date(conv.lastTimestamp), 'dd MMM HH:mm', { locale: tr })}
                            </span>
                          </div>
                          <p className="text-sm text-secondary-600 truncate mb-2">
                            {conv.lastMessage}
                          </p>
                          <div className="flex flex-wrap gap-1">
                            <span className={`inline-flex items-center gap-1 px-2 py-0.5 rounded-full text-xs font-medium ${statusInfo.color}`}>
                              <StatusIcon className="w-3 h-3" />
                              {statusInfo.label}
                            </span>
                            {conv.department && (
                              <span className="badge badge-info text-xs">
                                {conv.department}
                              </span>
                            )}
                            {conv.fotografCount > 0 && (
                              <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded-full text-xs font-medium bg-secondary-100 text-secondary-700">
                                <FiImage className="w-3 h-3" />
                                {conv.fotografCount}
                              </span>
                            )}
                          </div>
                        </div>
                      </div>
                    </div>
                  );
                })}
              </div>
            )}
          </div>
        </div>
      </div>

      {/* Sağ Panel - Konuşma Detayı */}
      <div className={`${isMobile && !selectedConversation ? 'hidden' : 'block'} ${isMobile ? 'w-full' : 'w-2/3'} flex flex-col`}>
        <div className="card flex-1 flex flex-col overflow-hidden">
          {selectedConversation ? (
            <>
              {/* Header - WhatsApp Tarzı */}
              <div className="px-4 py-3 bg-secondary-50 border-b border-secondary-200 flex items-center justify-between">
                <div className="flex items-center gap-3 flex-1">
                  {isMobile && (
                    <button
                      onClick={() => setSelectedConversation(null)}
                      className="p-2 hover:bg-secondary-100 rounded-sm"
                    >
                      <FiX className="w-5 h-5" />
                    </button>
                  )}
                  <div className="w-11 h-11 bg-primary-100 rounded-full flex items-center justify-center">
                    <FiUser className="w-5 h-5 text-primary-600" />
                  </div>
                  <div className="flex-1 min-w-0">
                    <h3 className="font-semibold text-secondary-900 truncate">{selectedConversation.user_id}</h3>
                    <p className="text-xs text-secondary-600">{selectedConversation.department}</p>
                  </div>
                </div>

                {/* Durum Menüsü */}
                <div className="relative">
                  <button
                    onClick={() => setShowStatusMenu(!showStatusMenu)}
                    className="p-2 hover:bg-secondary-200 rounded-sm transition-colors"
                  >
                    <FiMoreVertical className="w-5 h-5 text-secondary-700" />
                  </button>

                  {showStatusMenu && (
                    <>
                      <div
                        className="fixed inset-0 z-10"
                        onClick={() => setShowStatusMenu(false)}
                      />
                      <div className="absolute right-0 mt-2 w-64 bg-white rounded-sm shadow-lg border border-secondary-200 z-20 animate-fadeIn overflow-hidden">
                        <div className="py-1">
                          <button
                            onClick={() => {
                              handleStatusChange('in_progress');
                              setShowStatusMenu(false);
                            }}
                            className="w-full flex items-center gap-3 px-4 py-3 text-sm text-secondary-700 hover:bg-blue-50 transition-colors"
                          >
                            <FiClock className="w-4 h-4 text-blue-600" />
                            <span>İşlemde Olarak İşaretle</span>
                          </button>
                          <button
                            onClick={() => {
                              handleStatusChange('solved');
                              setShowStatusMenu(false);
                            }}
                            className="w-full flex items-center gap-3 px-4 py-3 text-sm text-secondary-700 hover:bg-green-50 transition-colors"
                          >
                            <FiCheckCircle className="w-4 h-4 text-green-600" />
                            <span>Çözüldü Olarak İşaretle</span>
                          </button>

                          {/* Admin için Departman Değiştir Butonu */}
                          {user?.role === 'admin' && (
                            <button
                              onClick={() => {
                                handleOpenReassignModal();
                                setShowStatusMenu(false);
                              }}
                              className="w-full flex items-center gap-3 px-4 py-3 text-sm text-blue-600 hover:bg-blue-50 transition-colors border-t border-secondary-100"
                            >
                              <FiArrowRightCircle className="w-4 h-4" />
                              <span>Departmanı Değiştir</span>
                            </button>
                          )}

                          {/* Hatalı Atama Bildir Butonu */}
                          {user?.role !== 'admin' && selectedConversation.status !== 'wrong_assignment' && (
                            <button
                              onClick={handleReportWrongAssignment}
                              className="w-full flex items-center gap-3 px-4 py-3 text-sm text-red-600 hover:bg-red-50 transition-colors border-t border-secondary-100"
                            >
                              <FiAlertTriangle className="w-4 h-4" />
                              <span>Hatalı Atama Bildir</span>
                            </button>
                          )}
                        </div>
                      </div>
                    </>
                  )}
                </div>
              </div>

              {/* Admin Reassign Alert */}
              {selectedConversation.status === 'wrong_assignment' && user?.role === 'admin' && (
                <div className="px-4 py-3 bg-red-50 border-b border-red-200 flex items-center justify-between">
                  <div className="flex items-center gap-2 text-red-700">
                    <FiAlertTriangle className="w-5 h-5" />
                    <span className="text-sm font-medium">Bu talep hatalı atama olarak bildirilmiş. Lütfen yeni departman atayın.</span>
                  </div>
                  <button
                    onClick={handleOpenReassignModal}
                    className="px-3 py-1.5 bg-red-600 hover:bg-red-700 text-white text-sm font-medium rounded-sm transition-colors flex items-center gap-2"
                  >
                    <FiArrowRightCircle className="w-4 h-4" />
                    Yeniden Ata
                  </button>
                </div>
              )}

              {/* Mesajlar - WhatsApp Tarzı */}
              <div className="flex-1 overflow-y-auto p-4 bg-gradient-to-b from-secondary-50 to-secondary-100">
                {detailLoading ? (
                  <div className="flex items-center justify-center h-full">
                    <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600"></div>
                  </div>
                ) : (
                  <div className="space-y-3 max-w-4xl mx-auto">
                    {/* Fotoğraflar */}
                    {selectedConversation.fotograflar?.length > 0 && (
                      <div className="flex justify-center mb-4">
                        <div className="bg-white/90 backdrop-blur-sm p-4 rounded-sm shadow-sm max-w-md">
                          <p className="text-sm font-medium text-secondary-700 mb-3 flex items-center gap-2">
                            <FiImage className="w-4 h-4 text-primary-600" />
                            {selectedConversation.fotograflar.length} Fotoğraf
                          </p>
                          <div className="grid grid-cols-3 gap-2">
                            {selectedConversation.fotograflar.map((foto, index) => (
                              <img
                                key={index}
                                src={foto.link}
                                alt={`Fotoğraf ${index + 1}`}
                                className="w-full h-24 object-cover rounded-sm cursor-pointer hover:opacity-90 transition-opacity shadow-sm"
                                onClick={() => {
                                  setSelectedImage(foto.link);
                                  setShowImageModal(true);
                                }}
                              />
                            ))}
                          </div>
                        </div>
                      </div>
                    )}

                    {/* Başlangıç Tarih Göstergesi */}
                    <div className="flex justify-center">
                      <div className="bg-white/80 backdrop-blur-sm px-4 py-1.5 rounded-full shadow-sm">
                        <span className="text-xs font-medium text-secondary-600">
                          {format(new Date(selectedConversation.started_at), 'dd MMMM yyyy', { locale: tr })}
                        </span>
                      </div>
                    </div>

                    {/* Mesaj Balonları */}
                    {selectedConversation.messages?.map((msg, index) => (
                      <div
                        key={index}
                        className={`flex ${msg.kimden === 'kullanıcı' ? 'justify-start' : 'justify-end'} animate-fadeIn`}
                      >
                        <div className={`max-w-[70%] ${msg.kimden === 'kullanıcı' ? '' : ''}`}>
                          <div
                            className={`px-4 py-2.5 rounded-sm shadow-sm ${msg.kimden === 'kullanıcı'
                              ? 'bg-white rounded-tl-none'
                              : 'bg-primary-500 text-white rounded-tr-none'
                              }`}
                            style={{
                              wordWrap: 'break-word',
                              overflowWrap: 'break-word'
                            }}
                          >
                            <div className={msg.kimden === 'kullanıcı' ? 'text-secondary-900' : 'text-white'}>
                              {formatCoordinateMessage(msg.text)}
                            </div>
                            <div className={`text-[10px] mt-1 ${msg.kimden === 'kullanıcı' ? 'text-secondary-500' : 'text-white/80'} text-right`}>
                              {format(new Date(msg.timestamp), 'HH:mm', { locale: tr })}
                            </div>
                          </div>
                        </div>
                      </div>
                    ))}
                    <div ref={messagesEndRef} />
                  </div>
                )}
              </div>

              {/* Bilgi ve Mesaj Gönderme Footer */}
              <div className="border-t border-secondary-200 bg-white">
                {/* Bilgi Satırı */}
                <div className="px-2 py-2 border-b border-secondary-100">
                  <div className="flex items-center gap-4 text-xs">
                    <div className="flex items-center gap-1.5">
                      <span className="text-secondary-500">Tip:</span>
                      <span className={`badge ${getMessageTypeColor(selectedConversation.messageType)} text-xs`}>
                        {selectedConversation.messageType}
                      </span>
                    </div>
                    <div className="flex items-center gap-1.5">
                      <span className="text-secondary-500">Durum:</span>
                      <span className={`badge ${getStatusInfo(selectedConversation.status).color} text-xs`}>
                        {getStatusInfo(selectedConversation.status).label}
                      </span>
                    </div>
                  </div>
                </div>

                {/* Mesaj Gönderme Alanı - WhatsApp Tarzı */}
                <div className="px-2 py-2 flex items-end gap-3">
                  <div className="h-11 flex-1">
                    <textarea
                      value={messageText}
                      onChange={(e) => setMessageText(e.target.value)}
                      onKeyPress={handleKeyPress}
                      placeholder="Mesaj yazın..."
                      rows="1"
                      className="w-full px-4 py-2.5 border border-secondary-300 rounded-sm focus:outline-none focus:ring-2 focus:ring-primary-500 focus:border-transparent resize-none"
                      style={{
                        minHeight: '44px',
                        maxHeight: '120px'
                      }}
                    />
                  </div>
                  <button
                    onClick={handleSendMessage}
                    disabled={!messageText.trim() || sendingMessage}
                    className={`w-11 h-11 rounded-full flex items-center justify-center transition-all ${messageText.trim() && !sendingMessage
                      ? 'bg-primary-600 hover:bg-primary-700 text-white shadow-lg hover:shadow-xl'
                      : 'bg-secondary-200 text-secondary-400 cursor-not-allowed'
                      }`}
                  >
                    {sendingMessage ? (
                      <div className="animate-spin rounded-full h-5 w-5 border-b-2 border-white"></div>
                    ) : (
                      <FiSend className="w-5 h-5" />
                    )}
                  </button>
                </div>
              </div>
            </>
          ) : (
            <div className="flex flex-col items-center justify-center h-full text-center p-6">
              <FiMessageSquare className="w-20 h-20 text-secondary-300 mb-4" />
              <h3 className="text-xl font-semibold text-secondary-900 mb-2">
                Konuşma Seçilmedi
              </h3>
              <p className="text-secondary-600">
                Detayları görüntülemek için sol taraftaki listeden bir konuşma seçin
              </p>
            </div>
          )}
        </div>
      </div>

      {/* Image Modal */}
      {
        showImageModal && (
          <div
            className="fixed inset-0 z-50 flex items-center justify-center bg-black bg-opacity-75 p-4"
            onClick={() => setShowImageModal(false)}
          >
            <div className="relative max-w-4xl max-h-full">
              <button
                onClick={() => setShowImageModal(false)}
                className="absolute top-4 right-4 p-2 bg-white rounded-full hover:bg-secondary-100 transition-colors"
              >
                <FiX className="w-6 h-6" />
              </button>
              <img
                src={selectedImage}
                alt="Büyük görüntü"
                className="max-w-full max-h-[90vh] object-contain rounded-sm"
              />
            </div>
          </div>
        )
      }

      {/* Reassign Modal */}
      {
        showReassignModal && (
          <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/50 backdrop-blur-sm p-4">
            <div className="bg-white rounded-sm shadow-xl w-full max-w-md p-6 animate-fadeIn">
              <h3 className="text-lg font-semibold text-secondary-900 mb-4 flex items-center gap-2">
                <FiArrowRightCircle className="w-5 h-5 text-primary-600" />
                Departman Yeniden Ata
              </h3>

              <div className="space-y-4">
                <div>
                  <label className="block text-sm font-medium text-secondary-700 mb-1">
                    Yeni Departman Seçin
                  </label>
                  <select
                    value={targetDepartment}
                    onChange={(e) => setTargetDepartment(e.target.value)}
                    className="w-full px-3 py-2 border border-secondary-300 rounded-sm focus:outline-none focus:ring-2 focus:ring-primary-500"
                  >
                    <option value="">Seçiniz...</option>
                    {departments
                      .filter(d => d.name !== selectedConversation?.department)
                      .map(dept => (
                        <option key={dept._id} value={dept.name}>
                          {dept.name}
                        </option>
                      ))
                    }
                  </select>
                </div>

                <div className="flex justify-end gap-3 mt-6">
                  <button
                    onClick={() => {
                      setShowReassignModal(false);
                      setTargetDepartment('');
                    }}
                    className="px-4 py-2 text-sm font-medium text-secondary-700 hover:bg-secondary-100 rounded-sm transition-colors"
                  >
                    İptal
                  </button>
                  <button
                    onClick={handleReassign}
                    disabled={!targetDepartment}
                    className={`px-4 py-2 text-sm font-medium text-white rounded-sm transition-colors ${targetDepartment
                      ? 'bg-primary-600 hover:bg-primary-700'
                      : 'bg-secondary-300 cursor-not-allowed'
                      }`}
                  >
                    Atamayı Tamamla
                  </button>
                </div>
              </div>
            </div>
          </div>
        )
      }

      {/* Report Wrong Assignment Confirmation Modal */}
      {
        showReportModal && (
          <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/50 backdrop-blur-sm p-4">
            <div className="bg-white rounded-sm shadow-xl w-full max-w-sm p-6 animate-fadeIn">
              <div className="flex items-center gap-3 mb-4 text-red-600">
                <div className="p-2 bg-red-100 rounded-full">
                  <FiAlertTriangle className="w-6 h-6" />
                </div>
                <h3 className="text-lg font-semibold text-secondary-900">
                  Hatalı Atama Bildir
                </h3>
              </div>

              <p className="text-secondary-600 mb-6">
                Bu talebin sizin departmanınıza ait olmadığını bildirmek üzeresiniz. Bu işlem sonrasında talep "Hatalı Atama" olarak işaretlenecek ve yönetici onayı bekleyecektir. Devam etmek istiyor musunuz?
              </p>

              <div className="flex justify-end gap-3">
                <button
                  onClick={() => setShowReportModal(false)}
                  className="px-4 py-2 text-sm font-medium text-secondary-700 hover:bg-secondary-100 rounded-sm transition-colors"
                >
                  İptal
                </button>
                <button
                  onClick={confirmReportWrongAssignment}
                  className="px-4 py-2 text-sm font-medium text-white bg-red-600 hover:bg-red-700 rounded-sm transition-colors shadow-sm"
                >
                  Evet, Bildir
                </button>
              </div>
            </div>
          </div>
        )
      }
    </div>
  );
};

export default Conversations;

