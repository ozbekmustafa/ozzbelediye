from pymongo import MongoClient
from datetime import datetime
import os
from dotenv import load_dotenv

load_dotenv()

MONGODB_URI = os.getenv('MONGODB_URI', 'mongodb://localhost:27017')
DB_NAME = os.getenv('DB_NAME', 'belediye_chatbot')

class ConversationManager:
    def __init__(self):
        print("MongoDB'ye bağlanılıyor...")
        self.client = MongoClient(MONGODB_URI)
        print("Veritabanı oluşturuluyor...")
        self.db = self.client[DB_NAME]
        print("Koleksiyon oluşturuluyor...")
        self.conversations = self.db.conversations
        
        # Koleksiyonu oluştur ve indeksleri ekle
        self._initialize_collection()
        
    def _initialize_collection(self):
        """Koleksiyonu ve gerekli indeksleri oluşturur"""
        try:
            # Koleksiyon yoksa oluştur
            if 'conversations' not in self.db.list_collection_names():
                print("Conversations koleksiyonu oluşturuluyor...")
                self.db.create_collection('conversations')
            
            # İndeksleri oluştur
            print("İndeksler oluşturuluyor...")
            self.conversations.create_index([("user_id", 1), ("status", 1)])
            self.conversations.create_index([("created_at", -1)])
            print("Veritabanı başarıyla hazırlandı!")
        except Exception as e:
            print(f"Veritabanı hazırlama hatası: {e}")
            raise
        
    def create_conversation(self, user_id):
        """Yeni bir konuşma oluşturur"""
        conversation = {
            'user_id': user_id,
            'messages': [],
            'son_departman': 'Bilinmiyor',
            'son_mesaj_tipi': 'bilgi isteme',
            'adres_bekleniyor': False,
            'created_at': datetime.now(),
            'updated_at': datetime.now(),
            'status': 'active'  # active, completed, archived
        }
        return self.conversations.insert_one(conversation)
        
    def get_conversation(self, user_id):
        """Kullanıcının aktif konuşmasını getirir"""
        return self.conversations.find_one({
            'user_id': user_id,
            'status': 'active'
        })
        
    def add_message(self, user_id, message, kimden='kullanıcı'):
        """Konuşmaya yeni mesaj ekler"""
        conversation = self.get_conversation(user_id)
        if not conversation:
            self.create_conversation(user_id)
            conversation = self.get_conversation(user_id)
            
        message_data = {
            'text': message,
            'kimden': kimden,
            'timestamp': datetime.now()
        }
        
        self.conversations.update_one(
            {'_id': conversation['_id']},
            {
                '$push': {'messages': message_data},
                '$set': {'updated_at': datetime.now()}
            }
        )
        
    def update_conversation_state(self, user_id, updates):
        """Konuşma durumunu günceller"""
        conversation = self.get_conversation(user_id)
        if conversation:
            updates['updated_at'] = datetime.now()
            self.conversations.update_one(
                {'_id': conversation['_id']},
                {'$set': updates}
            )
            
    def get_conversation_state(self, user_id):
        """Konuşma durumunu getirir"""
        conversation = self.get_conversation(user_id)
        if conversation:
            # Tüm durumları döndür
            state = {
                'son_departman': conversation.get('son_departman', 'Bilinmiyor'),
                'son_mesaj_tipi': conversation.get('son_mesaj_tipi', 'bilgi isteme'),
                'adres_bekleniyor': conversation.get('adres_bekleniyor', False),
                'aciklama_bekleniyor': conversation.get('aciklama_bekleniyor', False),
                'adres': conversation.get('adres', None),
                'aciklama': conversation.get('aciklama', None)
            }
            # Veritabanındaki diğer alanları da ekle
            for key, value in conversation.items():
                if key not in state:
                    state[key] = value
            return state
        return None
        
    def complete_conversation(self, user_id):
        """Konuşmayı tamamlandı olarak işaretler"""
        conversation = self.get_conversation(user_id)
        if conversation:
            self.conversations.update_one(
                {'_id': conversation['_id']},
                {
                    '$set': {
                        'status': 'completed',
                        'updated_at': datetime.now()
                    }
                }
            )
            
    def get_conversation_history(self, user_id, limit=5):
        """Kullanıcının son mesajlarını getirir"""
        conversation = self.get_conversation(user_id)
        if conversation and 'messages' in conversation:
            return conversation['messages'][-limit:]
        return [] 