const mongoose = require('mongoose');

const photoSchema = new mongoose.Schema({
  id: String,
  preview: String,
  mime_type: String,
  width: Number,
  height: Number,
  link: String
});

const messageSchema = new mongoose.Schema({
  text: String,
  kimden: String,
  timestamp: Date
});

const conversationSchema = new mongoose.Schema({
  conversation_id: {
    type: String,
    required: true,
    index: true
  },
  son_departman: {
    type: String,
    index: true
  },
  son_mesaj_tipi: String,
  adres_bekleniyor: Boolean,
  aciklama_bekleniyor: Boolean,
  adres: String,
  aciklama: String,
  fotograflar: [photoSchema],
  messages: [messageSchema],
  started_at: Date,
  status: {
    type: String,
    enum: ['active', 'completed', 'in_progress', 'feedback', 'solved', 'wrong_assignment', 'ai_resolved'],
    default: 'active',
    index: true
  },
  completed_at: Date
});

const dailyConversationSchema = new mongoose.Schema({
  user_id: {
    type: String,
    required: true,
    index: true
  },
  date: {
    type: Date,
    required: true
  },
  conversations: [conversationSchema],
  last_activity: {
    type: Date,
    default: Date.now,
    index: true
  },
  active_conversation: conversationSchema
});

// ID'leri kontrol eden middleware (eski projeyle uyumluluk için)
dailyConversationSchema.pre('save', function (next) {
  if (this.isModified('conversations') || this.isModified('active_conversation')) {
    // Tamamlanmış konuşmalar için ID kontrolü
    if (this.conversations) {
      this.conversations = this.conversations.map(conv => {
        if (!conv._id) {
          console.log('Yeni conversation ID oluşturuluyor...');
          conv._id = new mongoose.Types.ObjectId().toString();
        }
        return conv;
      });
    }

    // Aktif konuşma için ID kontrolü
    if (this.active_conversation && !this.active_conversation._id) {
      console.log('Yeni aktif conversation ID oluşturuluyor...');
      this.active_conversation._id = new mongoose.Types.ObjectId().toString();
    }
  }
  next();
});

// Koleksiyon adı 'daily_conversations' olacak (eski projeyle aynı)
module.exports = mongoose.model('daily_conversations', dailyConversationSchema);

