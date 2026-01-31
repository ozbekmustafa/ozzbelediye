const express = require('express');
const router = express.Router();
const DailyConversation = require('../models/Conversation');
const { protect, authorize } = require('../middleware/auth');
const axios = require('axios');

// Tüm route'lar korumalı
router.use(protect);

// WhatsApp mesaj gönderme fonksiyonu
const sendWhatsAppMessage = async (to, message) => {
  try {
    const toNumber = to.split('@')[0] || to;

    const headers = {
      "Authorization": `Bearer ${process.env.WHAPI_TOKEN}`,
      "Content-Type": "application/json",
      "Accept": "application/json"
    };

    const url = `${process.env.WHAPI_BASE_URL}/messages/text`;

    const payload = {
      "to": toNumber,
      "body": message,
      "preview_url": true
    };

    const response = await axios.post(url, payload, { headers });
    return { success: true, data: response.data };
  } catch (error) {
    console.error('WhatsApp mesaj gönderme hatası:', error.message);
    return { success: false, error: error.message };
  }
};

// @route   GET /api/conversations
// @desc    Kullanıcının yetkili olduğu departmanların konuşmalarını getir
// @access  Private (conversations:manage)
router.get('/', authorize('conversations:manage'), async (req, res) => {
  try {
    const { status, search, page = 1, limit = 50 } = req.query;

    // Kullanıcının departmanlarını al
    const userDepartments = req.user.departments.map(d => d?.name || d);

    console.log('Kullanıcı:', req.user.email);
    console.log('Kullanıcı departmanları:', userDepartments);
    console.log('Kullanıcı rolü:', req.user.role);

    // Admin tüm konuşmaları görebilir, diğerleri sadece kendi departmanlarını
    const departmentFilter = req.user.role === 'admin' ? {} : {
      $or: [
        { 'conversations.son_departman': { $in: userDepartments } },
        { 'active_conversation.son_departman': { $in: userDepartments } }
      ]
    };

    const dailyConversations = await DailyConversation.find(departmentFilter)
      .sort({ last_activity: -1 })
      .limit(parseInt(limit));

    const allConversations = [];

    dailyConversations.forEach(daily => {
      // Tamamlanmış konuşmaları ekle
      if (daily.conversations && Array.isArray(daily.conversations)) {
        daily.conversations.forEach(conv => {
          // Departman filtresi kontrolü (Admin her şeyi görür, kullanıcılar kendi departmanını görür ama 'wrong_assignment' olanları görmez)
          if (req.user.role === 'admin' || (userDepartments.includes(conv.son_departman) && conv.status !== 'wrong_assignment')) {
            const lastMessage = conv.messages[conv.messages.length - 1];
            allConversations.push({
              _id: conv.conversation_id,
              user_id: daily.user_id,
              lastMessage: lastMessage?.text || '',
              messageCount: conv.messages?.length || 0,
              fotografCount: conv.fotograflar?.length || 0,
              lastTimestamp: conv.completed_at || conv.started_at,
              department: conv.son_departman || 'Bilinmiyor',
              messageType: conv.son_mesaj_tipi || 'bilgi isteme',
              status: conv.status || 'completed',
              address: conv.adres || null,
              description: conv.aciklama || null
            });
          }
        });
      }

      // Aktif konuşma varsa ekle
      if (daily.active_conversation) {
        if (req.user.role === 'admin' || (userDepartments.includes(daily.active_conversation.son_departman) && daily.active_conversation.status !== 'wrong_assignment')) {
          const lastMessage = daily.active_conversation.messages?.[daily.active_conversation.messages.length - 1];
          allConversations.push({
            _id: daily.active_conversation.conversation_id,
            user_id: daily.user_id,
            lastMessage: lastMessage?.text || '',
            messageCount: daily.active_conversation.messages?.length || 0,
            fotografCount: daily.active_conversation.fotograflar?.length || 0,
            lastTimestamp: daily.last_activity,
            department: daily.active_conversation.son_departman || 'Bilinmiyor',
            messageType: daily.active_conversation.son_mesaj_tipi || 'bilgi isteme',
            status: 'active',
            address: daily.active_conversation.adres || null,
            description: daily.active_conversation.aciklama || null
          });
        }
      }
    });

    // Filtreleme
    let filteredConversations = allConversations;

    if (status && status !== '') {
      filteredConversations = filteredConversations.filter(c => c.status === status);
    }

    if (search && search.trim() !== '') {
      const searchLower = search.toLowerCase();
      filteredConversations = filteredConversations.filter(c =>
        c.user_id.toLowerCase().includes(searchLower) ||
        c.lastMessage.toLowerCase().includes(searchLower) ||
        c.department.toLowerCase().includes(searchLower)
      );
    }

    // Son aktiviteye göre sırala
    filteredConversations.sort((a, b) => new Date(b.lastTimestamp) - new Date(a.lastTimestamp));

    // Limit uygula (sayfalama için)
    const startIndex = (parseInt(page) - 1) * parseInt(limit);
    const endIndex = startIndex + parseInt(limit);
    const paginatedConversations = filteredConversations.slice(startIndex, endIndex);

    res.json({
      success: true,
      conversations: paginatedConversations,
      total: filteredConversations.length,
      page: parseInt(page),
      limit: parseInt(limit),
      pages: Math.ceil(filteredConversations.length / parseInt(limit))
    });
  } catch (error) {
    console.error('Konuşma listesi hatası:', error);
    res.status(500).json({
      success: false,
      message: error.message
    });
  }
});

// @route   GET /api/conversations/:conversationId
// @desc    Belirli bir konuşmanın detaylarını getir
// @access  Private (conversations:manage)
router.get('/:conversationId', authorize('conversations:manage'), async (req, res) => {
  try {
    const conversationId = req.params.conversationId;

    const daily = await DailyConversation.findOne({
      $or: [
        { 'conversations.conversation_id': conversationId },
        { 'active_conversation.conversation_id': conversationId }
      ]
    });

    if (!daily) {
      return res.status(404).json({
        success: false,
        message: 'Konuşma bulunamadı'
      });
    }

    // Konuşmayı bul
    let conversation = daily.conversations.find(c => c.conversation_id === conversationId);

    if (!conversation && daily.active_conversation?.conversation_id === conversationId) {
      conversation = daily.active_conversation;
    }

    if (!conversation) {
      return res.status(404).json({
        success: false,
        message: 'Konuşma bulunamadı'
      });
    }

    // Yetki kontrolü
    const userDepartments = req.user.departments.map(d => d?.name || d);
    if (req.user.role !== 'admin' && !userDepartments.includes(conversation.son_departman)) {
      return res.status(403).json({
        success: false,
        message: 'Bu konuşmayı görüntüleme yetkiniz yok'
      });
    }

    const conversationDetails = {
      _id: conversation.conversation_id,
      user_id: daily.user_id,
      department: conversation.son_departman,
      messageType: conversation.son_mesaj_tipi,
      status: conversation.status,
      address: conversation.adres,
      description: conversation.aciklama,
      started_at: conversation.started_at,
      completed_at: conversation.completed_at,
      messages: conversation.messages.map(msg => ({
        text: msg.text,
        kimden: msg.kimden,
        timestamp: msg.timestamp
      })),
      fotograflar: conversation.fotograflar ? conversation.fotograflar.map(foto => ({
        id: foto.id,
        preview: foto.preview,
        mime_type: foto.mime_type,
        width: foto.width,
        height: foto.height,
        link: foto.link
      })) : []
    };

    res.json({
      success: true,
      conversation: conversationDetails
    });
  } catch (error) {
    console.error('Konuşma detayı getirme hatası:', error);
    res.status(500).json({
      success: false,
      message: error.message
    });
  }
});

// @route   PATCH /api/conversations/:conversationId/status
// @desc    Konuşma durumunu güncelle
// @access  Private (conversations:manage)
router.patch('/:conversationId/status', authorize('conversations:manage'), async (req, res) => {
  try {
    const { conversationId } = req.params;
    const { status } = req.body;

    if (!status) {
      return res.status(400).json({
        success: false,
        message: 'Durum alanı zorunludur'
      });
    }

    const daily = await DailyConversation.findOne({
      $or: [
        { 'conversations.conversation_id': conversationId },
        { 'active_conversation.conversation_id': conversationId }
      ]
    });

    if (!daily) {
      return res.status(404).json({
        success: false,
        message: 'Konuşma bulunamadı'
      });
    }

    // Konuşmayı bul
    let conversation = daily.conversations.find(c => c.conversation_id === conversationId);
    let isActiveConversation = false;

    if (!conversation && daily.active_conversation?.conversation_id === conversationId) {
      conversation = daily.active_conversation;
      isActiveConversation = true;
    }

    if (!conversation) {
      return res.status(404).json({
        success: false,
        message: 'Konuşma detayı bulunamadı'
      });
    }

    // Yetki kontrolü
    const userDepartments = req.user.departments.map(d => d?.name || d);
    if (req.user.role !== 'admin' && req.user.role !== 'manager' && !userDepartments.includes(conversation.son_departman)) {
      return res.status(403).json({
        success: false,
        message: 'Bu işlemi yapma yetkiniz yok'
      });
    }

    // Durumu güncelle
    conversation.status = status;

    if (status === 'completed' || status === 'solved') {
      conversation.completed_at = new Date();
    }

    if (isActiveConversation) {
      daily.last_activity = new Date();
    }

    // Duruma göre otomatik mesaj gönder
    let statusMessage = '';
    switch (status) {
      case 'in_progress':
        statusMessage = 'Talebiniz işleme alınmıştır. En kısa sürede ilgili birim tarafından çözüme kavuşturulacaktır.';
        break;
      case 'solved':
        statusMessage = 'Talebiniz sonuçlandırılmıştır. Bizi tercih ettiğiniz için teşekkür eder, iyi günler dileriz. 😊';
        break;
      case 'feedback':
        statusMessage = 'Hizmet kalitemizi artırmak için geri bildiriminiz bizim için değerlidir.';
        break;
    }

    // Otomatik mesajı gönder ve kaydet
    if (statusMessage) {
      try {
        // WhatsApp mesajını gönder
        const whatsappResult = await sendWhatsAppMessage(daily.user_id, statusMessage);

        if (whatsappResult.success) {
          // Mesajı konuşmaya ekle
          conversation.messages.push({
            text: statusMessage,
            kimden: 'sistem',
            timestamp: new Date()
          });
        } else {
          console.error('WhatsApp mesajı gönderilemedi:', whatsappResult.error);
        }
      } catch (error) {
        console.error('Otomatik mesaj gönderme hatası:', error);
      }
    }

    await daily.save();

    res.json({
      success: true,
      message: 'Konuşma durumu başarıyla güncellendi'
    });
  } catch (error) {
    console.error('Durum güncelleme hatası:', error);
    res.status(500).json({
      success: false,
      message: 'Durum güncellenirken bir hata oluştu'
    });
  }
});

// @route   GET /api/conversations/stats/summary
// @desc    Konuşma istatistikleri
// @access  Private (conversations:manage)
router.get('/stats/summary', authorize('conversations:manage'), async (req, res) => {
  try {
    const userDepartments = req.user.departments.map(d => d?.name || d);

    const departmentFilter = req.user.role === 'admin' ? {} : {
      $or: [
        { 'conversations.son_departman': { $in: userDepartments } },
        { 'active_conversation.son_departman': { $in: userDepartments } }
      ]
    };

    const dailyConversations = await DailyConversation.find(departmentFilter);

    const stats = {
      toplamKonusma: 0,
      aktifKonusma: 0,
      islemdeKonusma: 0,
      cozulmusKonusma: 0,
      mesajTipleri: {
        sikayet: 0,
        talep: 0,
        oneri: 0,
        bilgiIsteme: 0
      },
      departmanlar: {}
    };

    dailyConversations.forEach(daily => {
      if (daily.conversations && Array.isArray(daily.conversations)) {
        daily.conversations.forEach(conv => {
          if (req.user.role === 'admin' || userDepartments.includes(conv.son_departman)) {
            stats.toplamKonusma++;

            if (conv.status === 'in_progress') stats.islemdeKonusma++;
            if (conv.status === 'solved') stats.cozulmusKonusma++;
            if (conv.status === 'active') stats.aktifKonusma++;

            if (conv.son_mesaj_tipi) {
              switch (conv.son_mesaj_tipi.toLowerCase()) {
                case 'şikayet': stats.mesajTipleri.sikayet++; break;
                case 'talep': stats.mesajTipleri.talep++; break;
                case 'öneri': stats.mesajTipleri.oneri++; break;
                case 'bilgi isteme': stats.mesajTipleri.bilgiIsteme++; break;
              }
            }

            if (conv.son_departman) {
              stats.departmanlar[conv.son_departman] = (stats.departmanlar[conv.son_departman] || 0) + 1;
            }
          }
        });
      }

      if (daily.active_conversation) {
        if (req.user.role === 'admin' || userDepartments.includes(daily.active_conversation.son_departman)) {
          stats.toplamKonusma++;
          stats.aktifKonusma++;

          if (daily.active_conversation.son_mesaj_tipi) {
            switch (daily.active_conversation.son_mesaj_tipi.toLowerCase()) {
              case 'şikayet': stats.mesajTipleri.sikayet++; break;
              case 'talep': stats.mesajTipleri.talep++; break;
              case 'bilgi isteme': stats.mesajTipleri.bilgiIsteme++; break;
            }
          }

          if (daily.active_conversation.son_departman) {
            stats.departmanlar[daily.active_conversation.son_departman] =
              (stats.departmanlar[daily.active_conversation.son_departman] || 0) + 1;
          }
        }
      }
    });

    res.json({
      success: true,
      stats
    });
  } catch (error) {
    console.error('İstatistik hatası:', error);
    res.status(500).json({
      success: false,
      message: error.message
    });
  }
});

// @route   POST /api/conversations/send-message
// @desc    WhatsApp mesaj gönder
// @access  Private (conversations:manage)
router.post('/send-message', authorize('conversations:manage'), async (req, res) => {
  try {
    const { message, conversationId } = req.body;

    if (!message || !conversationId) {
      return res.status(400).json({
        success: false,
        message: 'Mesaj ve konuşma ID alanları zorunludur'
      });
    }

    // Konuşmayı bul
    const daily = await DailyConversation.findOne({
      $or: [
        { 'conversations.conversation_id': conversationId },
        { 'active_conversation.conversation_id': conversationId }
      ]
    });

    if (!daily) {
      return res.status(404).json({
        success: false,
        message: 'Konuşma bulunamadı'
      });
    }

    // Konuşmayı bul
    let conversation = daily.conversations.find(c => c.conversation_id === conversationId);
    let isActiveConversation = false;

    // Aktif konuşmada ara
    if (!conversation && daily.active_conversation?.conversation_id === conversationId) {
      conversation = daily.active_conversation;
      isActiveConversation = true;
    }

    if (!conversation) {
      return res.status(404).json({
        success: false,
        message: 'Konuşma detayı bulunamadı'
      });
    }

    // Yetki kontrolü
    const userDepartments = req.user.departments.map(d => d?.name || d);
    if (req.user.role !== 'admin' && req.user.role !== 'manager' && !userDepartments.includes(conversation.son_departman)) {
      return res.status(403).json({
        success: false,
        message: 'Bu işlemi yapma yetkiniz yok'
      });
    }

    // WhatsApp mesajını gönder
    const whatsappResult = await sendWhatsAppMessage(daily.user_id, message);

    if (whatsappResult.success) {
      // Mesajı konuşmaya ekle
      conversation.messages.push({
        text: message,
        kimden: 'sistem',
        timestamp: new Date()
      });

      // Aktif konuşma ise last_activity'yi güncelle
      if (isActiveConversation) {
        daily.last_activity = new Date();
      }

      await daily.save();

      res.json({
        success: true,
        data: whatsappResult.data,
        message: 'Mesaj başarıyla WhatsApp\'a gönderildi ve kaydedildi'
      });
    } else {
      // WhatsApp gönderimi başarısız olsa bile mesajı kaydet
      conversation.messages.push({
        text: message,
        kimden: 'sistem',
        timestamp: new Date()
      });

      if (isActiveConversation) {
        daily.last_activity = new Date();
      }

      await daily.save();

      res.status(500).json({
        success: false,
        message: `WhatsApp mesajı gönderilemedi: ${whatsappResult.error}. Mesaj veritabanına kaydedildi.`
      });
    }
  } catch (error) {
    console.error('Mesaj gönderme hatası:', error);
    res.status(500).json({
      success: false,
      message: 'Mesaj gönderilirken bir hata oluştu'
    });
  }
});

// @route   POST /api/conversations/:conversationId/report-wrong
// @desc    Hatalı atama bildir
// @access  Private (conversations:manage)
router.post('/:conversationId/report-wrong', authorize('conversations:manage'), async (req, res) => {
  try {
    const { conversationId } = req.params;

    const daily = await DailyConversation.findOne({
      $or: [
        { 'conversations.conversation_id': conversationId },
        { 'active_conversation.conversation_id': conversationId }
      ]
    });

    if (!daily) {
      return res.status(404).json({
        success: false,
        message: 'Konuşma bulunamadı'
      });
    }

    // Konuşmayı bul
    let conversation = daily.conversations.find(c => c.conversation_id === conversationId);
    let isActiveConversation = false;

    if (!conversation && daily.active_conversation?.conversation_id === conversationId) {
      conversation = daily.active_conversation;
      isActiveConversation = true;
    }

    if (!conversation) {
      return res.status(404).json({
        success: false,
        message: 'Konuşma detayı bulunamadı'
      });
    }

    // Yetki kontrolü - Sadece departman yetkilisi yapabilir
    const userDepartments = req.user.departments.map(d => d?.name || d);

    // Eğer admin değilse ve departman yetkisi yoksa engelle
    // (Admin zaten her şeyi reassign edebilir ama burada departman çalışanının "bu bana ait değil" demesi senaryosu var)
    if (req.user.role !== 'admin' && !userDepartments.includes(conversation.son_departman)) {
      // Kullanıcı zaten kendi departmanına ait olmayan bir ticketi göremez (GET endpointindeki filtre nedeniyle)
      // Ama yine de güvenlik önlemi olarak dursun
      return res.status(403).json({
        success: false,
        message: 'Bu işlemi yapma yetkiniz yok'
      });
    }

    // Durumu güncelle
    conversation.status = 'wrong_assignment';

    // Sistem mesajı ekle
    // Sistem mesajı eklenmiyor (Kullanıcı isteği üzerine sadece durum değişecek)
    // const sysMessage = `⚠️ Departman yetkilisi (${req.user.firstName} ${req.user.lastName}) tarafından hatalı atama bildirildi.`;
    // conversation.messages.push({...});

    if (isActiveConversation) {
      daily.last_activity = new Date();
    }

    await daily.save();

    res.json({
      success: true,
      message: 'Hatalı atama bildirimi yapıldı'
    });

  } catch (error) {
    console.error('Hatalı atama bildirme hatası:', error);
    res.status(500).json({
      success: false,
      message: 'İşlem sırasında bir hata oluştu'
    });
  }
});

// @route   POST /api/conversations/:conversationId/reassign
// @desc    Departman yeniden ata (Admin only)
// @access  Private (conversations:manage)
router.post('/:conversationId/reassign', authorize('conversations:manage'), async (req, res) => {
  try {
    const { conversationId } = req.params;
    const { department } = req.body; // Yeni departman adı

    if (!department) {
      return res.status(400).json({
        success: false,
        message: 'Yeni departman adı zorunludur'
      });
    }

    // Sadece admin yapabilir
    if (req.user.role !== 'admin') {
      return res.status(403).json({
        success: false,
        message: 'Bu işlem sadece yöneticiler tarafından yapılabilir'
      });
    }

    const daily = await DailyConversation.findOne({
      $or: [
        { 'conversations.conversation_id': conversationId },
        { 'active_conversation.conversation_id': conversationId }
      ]
    });

    if (!daily) {
      return res.status(404).json({
        success: false,
        message: 'Konuşma bulunamadı'
      });
    }

    let conversation = daily.conversations.find(c => c.conversation_id === conversationId);
    let isActiveConversation = false;

    if (!conversation && daily.active_conversation?.conversation_id === conversationId) {
      conversation = daily.active_conversation;
      isActiveConversation = true;
    }

    if (!conversation) {
      return res.status(404).json({
        success: false,
        message: 'Konuşma detayı bulunamadı'
      });
    }

    const oldDept = conversation.son_departman;

    // Departmanı ve durumu güncelle
    conversation.son_departman = department;

    // Eğer hatalı atamadaysa active çek, yoksa mevcut durumunu koru veya active yap
    // Genelde departman değişince ticket yeniden değerlendirilecek demektir -> active
    conversation.status = 'active';

    // Sistem mesajı gönderilmiyor (Kullanıcı isteği)
    // const sysMessage = `🔄 Admin tarafından ${oldDept} departmanından ${department} departmanına yönlendirildi.`;
    // conversation.messages.push({...});

    if (isActiveConversation) {
      daily.last_activity = new Date();
    }

    // WhatsApp bildirimi göndermek iyi olabilir (Kullanıcıya bilgi vermek için)
    // Şu an sadece sistem içine kaydediyoruz.

    await daily.save();

    res.json({
      success: true,
      message: `Konuşma başarıyla ${department} departmanına atandı`
    });

  } catch (error) {
    console.error('Yeniden atama hatası:', error);
    res.status(500).json({
      success: false,
      message: 'Atama işlemi sırasında bir hata oluştu'
    });
  }
});

module.exports = router;

