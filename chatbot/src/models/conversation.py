from pymongo import MongoClient
from datetime import datetime, timedelta
import os
from dotenv import load_dotenv
from typing import Optional

load_dotenv()

MONGODB_URI = os.getenv('MONGODB_URI', 'mongodb://localhost:27017')
DB_NAME = os.getenv('DB_NAME', 'belediye_chatbot')

class ConversationManager:
    def __init__(self):
        print("MongoDB'ye bağlanılıyor...")
        self.client = MongoClient(MONGODB_URI)
        print("Veritabanı oluşturuluyor...")
        self.db = self.client[DB_NAME]
        self.conversations = self.db.daily_conversations
        self.departments_collection = self.db.departments
        self.settings_collection = self.db.settings # Ayarlar koleksiyonu
        self.users = self.db.chatbot_users # Chatbot kullanıcıları (Dashboard users ile çakışmaması için)

    def get_user_consent(self, user_id: str) -> bool:
        """Kullanıcının KVKK onayı verip vermediğini kontrol eder"""
        user = self.users.find_one({"user_id": user_id})
        return user.get("consent_given", False) if user else False

    def set_user_consent(self, user_id: str, status: bool) -> None:
        """Kullanıcının KVKK onay durumunu günceller"""
        self.users.update_one(
            {"user_id": user_id},
            {
                "$set": {
                    "consent_given": status,
                    "consent_date": datetime.utcnow(),
                    "last_interaction": datetime.utcnow()
                }
            },
            upsert=True
        )

    def get_settings(self) -> dict:
        """Veritabanından sistem ayarlarını çeker"""
        try:
            settings_cursor = self.settings_collection.find()
            config = {}
            for s in settings_cursor:
                config[s['key']] = s['value']
            return config
        except Exception as e:
            print(f"Ayarlar çekilirken hata: {e}")
            return {}
        
        # Koleksiyonu oluştur ve indeksleri ekle
        self._initialize_collection()
        
    def _initialize_collection(self):
        """Koleksiyonu ve gerekli indeksleri oluşturur"""
        try:
            # Koleksiyon yoksa oluştur
            if 'daily_conversations' not in self.db.list_collection_names():
                print("Daily conversations koleksiyonu oluşturuluyor...")
                self.db.create_collection('daily_conversations')
            
            # İndeksleri oluştur
            print("İndeksler oluşturuluyor...")
            self.conversations.create_index([("user_id", 1), ("date", 1)], unique=True)  # Her kullanıcı için günlük tekil kayıt
            self.conversations.create_index([("last_activity", -1)])
            print("Veritabanı başarıyla hazırlandı!")
        except Exception as e:
            print(f"Veritabanı hazırlama hatası: {e}")
            raise

    def _get_today_conversation(self, user_id):
        """Kullanıcının bugünkü konuşma kaydını getirir veya oluşturur"""
        # UTC gün başlangıcı
        today = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
        conversation = self.conversations.find_one({
            'user_id': user_id,
            'date': today
        })

        if not conversation:
            # Yeni konuşma ID'si oluştur
            conversation_id = f"{user_id}_{datetime.utcnow().strftime('%Y%m%d%H%M%S')}"
            
            # Yeni günlük kayıt oluştur
            conversation = {
                'user_id': user_id,
                'date': today,
                'conversations': [],  # Günlük konuşmaları tutacak liste
                'last_activity': datetime.utcnow(),
                'active_conversation': {  # Aktif konuşma durumu
                    'conversation_id': conversation_id,
                    'son_departman': 'Bilinmiyor',
                    'son_mesaj_tipi': 'bilgi isteme',
                    'adres_bekleniyor': False,
                    'aciklama_bekleniyor': False,
                    'adres': None,
                    'aciklama': None,
                    'fotograflar': [],
                    'started_at': datetime.utcnow()
                }
            }
            self.conversations.insert_one(conversation)
            return conversation
        return conversation
        
    def create_conversation(self, user_id):
        """Yeni bir konuşma başlatır"""
        daily_record = self._get_today_conversation(user_id)
        
        # Önceki aktif konuşmayı tamamla
        if daily_record.get('active_conversation'):
            old_conversation = daily_record['active_conversation']
            
            # Eğer önceki konuşmada sadece karşılama mesajı varsa
            if (len(old_conversation.get('messages', [])) == 1 and 
                old_conversation.get('son_departman') == 'Bilinmiyor' and 
                old_conversation.get('son_mesaj_tipi') == 'bilgi isteme'):
                # Yeni konuşmayı başlat ve önceki mesajları koru
                new_conversation = {
                    'conversation_id': old_conversation['conversation_id'],  # Aynı ID'yi kullan
                    'son_departman': 'Bilinmiyor',
                    'son_mesaj_tipi': 'bilgi isteme',
                    'adres_bekleniyor': False,
                    'aciklama_bekleniyor': False,
                    'adres': None,
                    'aciklama': None,
                    'fotograflar': [],
                    'messages': old_conversation.get('messages', []),  # Mesajları koru
                    'started_at': old_conversation.get('started_at', datetime.utcnow()),  # Başlangıç zamanını koru
                    'status': 'active'
                }
            else:
                # Normal konuşma tamamlama işlemi
                old_conversation['completed_at'] = datetime.utcnow()
                old_conversation['status'] = 'completed'
                
                # Tamamlanan konuşmayı listeye ekle
                self.conversations.update_one(
                    {'_id': daily_record['_id']},
                    {'$push': {'conversations': old_conversation}}
                )
                
                # Yeni konuşma ID'si oluştur
                conversation_id = f"{user_id}_{datetime.utcnow().strftime('%Y%m%d%H%M%S')}"
                
                # Yeni aktif konuşma oluştur
                new_conversation = {
                    'conversation_id': conversation_id,
                    'son_departman': 'Bilinmiyor',
                    'son_mesaj_tipi': 'bilgi isteme',
                    'adres_bekleniyor': False,
                    'aciklama_bekleniyor': False,
                    'adres': None,
                    'aciklama': None,
                    'fotograflar': [],
                    'messages': [],
                    'started_at': datetime.utcnow(),
                    'status': 'active'
                }
        else:
            # Yeni konuşma ID'si oluştur
            conversation_id = f"{user_id}_{datetime.utcnow().strftime('%Y%m%d%H%M%S')}"
            
            # İlk konuşmayı oluştur
            new_conversation = {
                'conversation_id': conversation_id,
                'son_departman': 'Bilinmiyor',
                'son_mesaj_tipi': 'bilgi isteme',
                'adres_bekleniyor': False,
                'aciklama_bekleniyor': False,
                'adres': None,
                'aciklama': None,
                'fotograflar': [],
                'messages': [],
                'started_at': datetime.utcnow(),
                'status': 'active'
            }
        
        # Aktif konuşmayı güncelle
        self.conversations.update_one(
            {'_id': daily_record['_id']},
            {
                '$set': {
                    'active_conversation': new_conversation,
                    'last_activity': datetime.utcnow()
                }
            }
        )
        
    def get_conversation(self, user_id):
        """Kullanıcının aktif konuşmasını getirir"""
        daily_record = self._get_today_conversation(user_id)
        return daily_record.get('active_conversation') if daily_record else None
        
    def add_message(self, user_id, message, kimden='kullanıcı'):
        """Konuşmaya yeni mesaj ekler"""
        daily_record = self._get_today_conversation(user_id)
        
        # Eğer aktif konuşma yoksa, son kapatılanı geri açmayı dene (Session Stitching)
        if not daily_record.get('active_conversation'):
            if self.reopen_conversation(user_id):
                 daily_record = self._get_today_conversation(user_id)
            else:
                self.create_conversation(user_id)
                daily_record = self._get_today_conversation(user_id)
        
        message_data = {
            'text': message,
            'kimden': kimden,
            'timestamp': datetime.utcnow()
        }
        
        # Aktif konuşmaya mesajı ekle
        self.conversations.update_one(
            {'_id': daily_record['_id']},
            {
                '$push': {'active_conversation.messages': message_data},
                '$set': {'last_activity': datetime.utcnow()}
            }
        )
        
    def update_conversation_state(self, user_id, updates):
        """Konuşma durumunu günceller"""
        daily_record = self._get_today_conversation(user_id)
        
        # Eğer aktif konuşma yoksa, yeni bir konuşma başlat
        if not daily_record.get('active_conversation'):
            self.create_conversation(user_id)
            daily_record = self._get_today_conversation(user_id)
        
        update_fields = {}
        for key, value in updates.items():
            # konum anahtarını adres olarak kaydet
            if key == 'konum':
                update_fields['active_conversation.adres'] = value
                update_fields['active_conversation.adres_bekleniyor'] = False
            else:
                update_fields[f'active_conversation.{key}'] = value
        update_fields['last_activity'] = datetime.utcnow()
        
        # Eğer açıklama varsa, açıklama alanını güncelle
        if 'aciklama' in updates:
            update_fields['active_conversation.aciklama'] = updates['aciklama']
            update_fields['active_conversation.aciklama_bekleniyor'] = False
        
        self.conversations.update_one(
            {'_id': daily_record['_id']},
            {'$set': update_fields}
        )
            
    def get_conversation_state(self, user_id):
        """Konuşma durumunu getirir"""
        daily_record = self._get_today_conversation(user_id)
        return daily_record.get('active_conversation') if daily_record else None
        
    def complete_conversation(self, user_id, final_status='completed'):
        """Konuşmayı tamamlandı olarak işaretler"""
        daily_record = self._get_today_conversation(user_id)
        
        if daily_record and daily_record.get('active_conversation'):
            active_conv = daily_record['active_conversation']
            
            # Eğer sadece karşılama mesajı varsa ve henüz bir departman/mesaj tipi belirlenmemişse
            # konuşmayı tamamlama
            if (len(active_conv.get('messages', [])) == 1 and 
                active_conv.get('son_departman') == 'Bilinmiyor' and 
                active_conv.get('son_mesaj_tipi') == 'bilgi isteme' and
                active_conv['messages'][0]['text'].lower() in ["merhaba", "selam", "selamlar", "merhabalar", "hi", "hello", "selamın aleyküm"]):
                return
            
            active_conv['completed_at'] = datetime.utcnow()
            active_conv['status'] = final_status
            
            # Tamamlanan konuşmayı listeye ekle ve aktif konuşmayı temizle
            self.conversations.update_one(
                {'_id': daily_record['_id']},
                {
                    '$push': {'conversations': active_conv},
                    '$set': {
                        'active_conversation': None,
                        'last_activity': datetime.utcnow()
                    }
                }
            )

    def reopen_conversation(self, user_id, threshold_minutes=15):
        """Kapatılmış bir konuşmayı (eğer yeterince yeniyse) geri açar"""
        daily_record = self._get_today_conversation(user_id)
        if not daily_record or not daily_record.get('conversations'):
            return False
            
        last_conv = daily_record['conversations'][-1]
        
        # Sadece AI tarafından çözülmüş veya beklemede olanları geri aç
        # Admin tarafından manuel kapatılanlar (solved/completed) geri açılmasın
        if last_conv.get('status') not in ['ai_resolved', 'waiting']:
            return False
            
        completed_at = last_conv.get('completed_at')
        if not completed_at:
            return False
            
        # Zaman kontrolü
        diff = datetime.utcnow() - completed_at
        if diff.total_seconds() > threshold_minutes * 60:
            return False
            
        # Geri aç
        active_version = last_conv.copy()
        active_version['status'] = 'active' # Geri açılınca tekrar aktif
        
        self.conversations.update_one(
            {'_id': daily_record['_id']},
            {
                '$set': {'active_conversation': active_version},
                '$pop': {'conversations': 1} # Son elemanı listeden çıkar
            }
        )
        print(f">>> Konuşma geri açıldı (Session Stitching): {last_conv['conversation_id']}")
        return True
            
    def get_conversation_history(self, user_id, limit=5):
        """Kullanıcının son mesajlarını getirir"""
        daily_record = self._get_today_conversation(user_id)
        
        if daily_record:
            active_messages = daily_record.get('active_conversation', {}).get('messages', [])
            # Sadece aktif konuşmanın mesajlarını döndür
            return sorted(active_messages, key=lambda x: x['timestamp'])[-limit:]
        
        return []

    def get_daily_stats(self, user_id):
        """Kullanıcının günlük istatistiklerini getirir"""
        daily_record = self._get_today_conversation(user_id)
        
        if not daily_record:
            return None
            
        stats = {
            'total_conversations': len(daily_record.get('conversations', [])) + (1 if daily_record.get('active_conversation') else 0),
            'total_messages': sum(len(conv.get('messages', [])) for conv in daily_record.get('conversations', [])),
            'active_conversation': bool(daily_record.get('active_conversation')),
            'first_activity': daily_record.get('date'),
            'last_activity': daily_record.get('last_activity')
        }
        
        if daily_record.get('active_conversation'):
            stats['total_messages'] += len(daily_record['active_conversation'].get('messages', []))
            
        return stats 

    def get_last_message_time(self, user_id: str) -> Optional[datetime]:
        """Kullanıcının son mesaj zamanını getirir"""
        daily_record = self._get_today_conversation(user_id)
        
        if not daily_record:
            return None
            
        # Aktif konuşmadaki son mesaj zamanını kontrol et
        if daily_record.get('active_conversation'):
            messages = daily_record['active_conversation'].get('messages', [])
            if messages:
                return messages[-1]['timestamp']
                
        # Tamamlanmış konuşmalardaki son mesaj zamanını kontrol et
        last_message_time = None
        for conv in daily_record.get('conversations', []):
            messages = conv.get('messages', [])
            if messages:
                message_time = messages[-1]['timestamp']
                if not last_message_time or message_time > last_message_time:
                    last_message_time = message_time
                    
        return last_message_time 

    def get_active_departments(self):
        """Aktif departman isimlerini listede döndürür"""
        try:
            depts = self.departments_collection.find({'isActive': True}, {'name': 1, '_id': 0})
            return [dept['name'] for dept in depts]
        except Exception as e:
            print(f"Departman getirme hatası: {e}")
            return []