from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
from src.chatbot.chatbot import BelediyeChatbot, MesajTipi, Departman
import os
from dotenv import load_dotenv
from typing import Dict, Any, List, Optional, Union
from dataclasses import dataclass
from enum import Enum
from datetime import datetime

# .env dosyasını yükle
load_dotenv()

class MesajTuru(Enum):
    """Mesaj türlerini tanımlar"""
    TEXT = "text"
    INTERACTIVE = "interactive"
    REPLY = "reply"
    LOCATION = "location"
    IMAGE = "image"

@dataclass
class WebhookVeri:
    """Webhook verilerini tutar"""
    messages: List[Dict[str, Any]]
    status: str = "success"
    error: Optional[str] = None

class WebhookIsleyici:
    """Webhook isteklerini işler"""
    def __init__(self, chatbot: BelediyeChatbot):
        self.chatbot = chatbot
        
    def mesaj_isle(self, message: Dict[str, Any]) -> None:
        """Gelen mesajı işler"""
        if message.get('from_me', False):
            print("Kendi gönderdiğimiz mesaj, işlenmeyecek")
            return
            
        print("\n--- Yeni Mesaj İşleniyor ---")
        message_type = message.get('type')
        chat_id = message.get('chat_id', '').split('@')[0]
        
        if message_type == MesajTuru.TEXT.value:
            self._metin_mesaji_isle(message, chat_id)
        elif message_type in [MesajTuru.INTERACTIVE.value, MesajTuru.REPLY.value]:
            self._buton_mesaji_isle(message, chat_id)
        elif message_type == MesajTuru.LOCATION.value:
            self._konum_mesaji_isle(message, chat_id)
        elif message_type == MesajTuru.IMAGE.value:
            self._fotograf_mesaji_isle(message, chat_id)
            
    def _metin_mesaji_isle(self, message: Dict[str, Any], chat_id: str) -> None:
        """Metin mesajını işler"""
        print("\n=== METİN MESAJI ALINDI ===")
        message_text = message.get('text', {}).get('body', '')
        print(f"Mesaj içeriği: {message_text}")
        
        # Konuşma durumunu kontrol et
        durum = self.chatbot.conversation_manager.get_conversation_state(chat_id)
        
        # Son mesaj zamanını kontrol et
        son_mesaj_zamani = self.chatbot.conversation_manager.get_last_message_time(chat_id)
        simdi = datetime.now()
        
        # Eğer aktif konuşma yoksa veya son mesaj 12 saatten eskiyse karşılama mesajı gönder
        if not durum or (son_mesaj_zamani and (simdi - son_mesaj_zamani).total_seconds() > 43200):  # 43200 saniye = 12 saat
            self._karsilama_mesaji_isle(chat_id)
            return
            
        # Mesajı kaydet
        self.chatbot.conversation_manager.add_message(chat_id, message_text, kimden='kullanıcı')
        
        # Konuşma durumunu kontrol et
        print(f"Mevcut durum: {durum}")
        
        # Açıklama bekleniyor kontrolü
        if durum and durum.get('aciklama_bekleniyor') == True:
            self._aciklama_bekleniyor_isle(message_text, chat_id, durum)
            return
            
        # Adres kontrolü
        if (durum and durum.get('adres_bekleniyor') == True) or self.chatbot.nlp_model.adres_kontrol(message_text.lower()):
            self._adres_kontrol_isle(message_text, chat_id, durum)
            return
            
        # Karşılama mesajları kontrolü
        if self._karsilama_mesaji_mi(message_text):
            self._karsilama_mesaji_isle(chat_id)
            return
            
        # Teşekkür mesajları kontrolü
        if self._tesekkur_mesaji_mi(message_text):
            self._tesekkur_mesaji_isle(chat_id)
            return
            
        # Güle güle mesajları kontrolü
        if self._gule_gule_mesaji_mi(message_text):
            self._gule_gule_mesaji_isle(chat_id)
            return
            
        # Anlamlı mesaj kontrolü
        siniflandirma_sonucu = self.chatbot.mesaj_siniflandir(message_text)
        if siniflandirma_sonucu.departman != None and siniflandirma_sonucu.kategori != None:
            self._anlamli_mesaj_isle(message_text, chat_id, siniflandirma_sonucu, durum)
            return
            
        # Mevcut konuşma durumu kontrolü
        if durum:
            if self._mevcut_durum_kontrol_isle(message_text, chat_id, durum) == True:
                return
            
        # Hiçbir koşul sağlanmadıysa
        print("Mesaj anlaşılamadı")
        self.chatbot.send_text_message(chat_id, "Lütfen talebinizi daha açık bir şekilde belirtir misiniz?")
        
    def _buton_mesaji_isle(self, message: Dict[str, Any], chat_id: str) -> None:
        """Buton mesajını işler"""
        button_id = None
        button_title = None
        
        if message.get('type') == MesajTuru.REPLY.value:
            reply_data = message.get('reply', {})
            if reply_data.get('type') == 'buttons_reply':
                button_id = reply_data.get('buttons_reply', {}).get('id', '').replace('ButtonsV3:', '')
                button_title = reply_data.get('buttons_reply', {}).get('title', '')
            
        print(f"Buton yanıtı alındı - ID: {button_id}, Title: {button_title}")
        
        # Kategori seçimi kontrolü
        kategori_button_ids = [f"{kategori.lower()}_button" for kategori in self.chatbot.kategori_labels['id_to_kategori'].values()]
        if button_id in kategori_button_ids:
            self._mesaj_tipi_secimi_isle(button_title, chat_id)
            return
            
        # Departman seçimi kontrolü
        departman_button_ids = [f"{departman.lower().replace(' ', '_')}_button" for departman in self.chatbot.departman_labels['id_to_departman'].values()]
        if button_id in departman_button_ids:
            self._departman_secimi_isle(button_title, chat_id)
            return
            
    def _konum_mesaji_isle(self, message: Dict[str, Any], chat_id: str) -> None:
        """Konum mesajını işler"""
        print("\n=== KONUM MESAJI ALINDI ===")
        location_data = message.get('location', {})
        latitude = location_data.get('latitude')
        longitude = location_data.get('longitude')
        konum_str = f"Enlem: {latitude}, Boylam: {longitude}"
        print(f"Konum bilgisi: {konum_str}")

        # Konuşma durumunu kontrol et
        durum = self.chatbot.conversation_manager.get_conversation_state(chat_id)
        if durum and durum.get('adres_bekleniyor') == True:
            # Konum mesajını kaydet
            self.chatbot.conversation_manager.add_message(chat_id, konum_str, kimden='kullanıcı')
            self._konum_ile_talep_tamamla(chat_id, durum, konum_str)
            return
            
        # Yeni konuşma başlat
        self.chatbot.conversation_manager.create_conversation(chat_id)
        self.chatbot.conversation_manager.update_conversation_state(chat_id, {
            'adres': konum_str,
            'aciklama_bekleniyor': True
        })
        yanit = "Belirttiğiniz konumda yaşadığınız sorunu detaylı bir şekilde açıklayınız."
        self.chatbot.conversation_manager.add_message(chat_id, yanit, kimden='bot')
        self.chatbot.send_text_message(chat_id, yanit)
        
    def _fotograf_mesaji_isle(self, message: Dict[str, Any], chat_id: str) -> None:
        """Fotoğraf mesajını işler"""
        print("\n=== FOTOĞRAF MESAJI ALINDI ===")
        image_data = message.get('image', {})
        image_id = image_data.get('id')
        print(f"Fotoğraf ID: {image_id}")
        
        # Konuşma durumunu kontrol et
        durum = self.chatbot.conversation_manager.get_conversation_state(chat_id)
        if durum:
            # Fotoğrafları kaydet
            fotograflar = durum.get('fotograflar', [])
            fotograflar.append(image_data)
            self.chatbot.conversation_manager.update_conversation_state(chat_id, {
                'fotograflar': fotograflar
            })
            print(f"Fotoğraf kaydedildi. Toplam fotoğraf sayısı: {len(fotograflar)}")
            
            # Eğer adres varsa talebi tamamla
            if durum.get('adres'):
                self._fotograf_ile_talep_tamamla(chat_id, durum)
                return
                
        # Yeni konuşma başlat
        self.chatbot.conversation_manager.create_conversation(chat_id)
        self.chatbot.conversation_manager.update_conversation_state(chat_id, {
            'fotograflar': [image_data],
            'aciklama_bekleniyor': True
        })
        yanit = "Fotoğrafınız alındı. Lütfen yaşadığınız sorunu detaylı bir şekilde açıklayınız."
        self.chatbot.conversation_manager.add_message(chat_id, yanit, kimden='bot')
        self.chatbot.send_text_message(chat_id, yanit)
        
    def _aciklama_bekleniyor_isle(self, message_text: str, chat_id: str, durum: Dict[str, Any]) -> None:
        """Açıklama bekleniyor durumunu işler"""
        print("DURUM: Açıklama bekleniyor durumunda mesaj alındı")
        
        # Açıklamayı analiz et
        siniflandirma_sonucu = self.chatbot.mesaj_siniflandir(message_text)
        
        # Konuşma durumunu güncelle
        yeni_durum = {
            'aciklama': message_text,
            'aciklama_bekleniyor': False,
            'son_departman': siniflandirma_sonucu.departman,
            'son_kategori': siniflandirma_sonucu.kategori,
            'son_mesaj_tipi': siniflandirma_sonucu.kategori.lower()
        }
            
        self.chatbot.conversation_manager.update_conversation_state(chat_id, yeni_durum)
        
        # Eğer adres zaten varsa talebi tamamla
        if durum.get('adres'):
            self._talep_tamamla(chat_id, yeni_durum)
            return
            
        # Adres iste
        print("Adres isteniyor...")
        yeni_durum['adres_bekleniyor'] = True
        self.chatbot.conversation_manager.update_conversation_state(chat_id, yeni_durum)
        yanit = "📍Konu hakkında sizlere destek olabilmemiz adına lütfen adres yazınız veya konumunuzu paylaşınız."
        self.chatbot.send_text_message(chat_id, yanit)
        
    def _adres_kontrol_isle(self, message_text: str, chat_id: str, durum: Optional[Dict[str, Any]]) -> None:
        """Adres kontrolünü işler"""
        print("Metin içinde adres tespit edildi")
        
        if durum and durum.get('adres_bekleniyor') == True:
            print("Adres bekleniyor durumunda adres alındı")
            # Adres mesajını kaydet
            #self.chatbot.conversation_manager.add_message(chat_id, message_text, kimden='kullanıcı')
            self._talep_tamamla(chat_id, durum)
            return
            
        print("Adres beklenmediği halde adres alındı")
        # Yeni konuşma başlat
        self.chatbot.conversation_manager.create_conversation(chat_id)
        # Adres mesajını kaydet
        self.chatbot.conversation_manager.add_message(chat_id, message_text, kimden='kullanıcı')
        # Adresi kaydet
        self.chatbot.conversation_manager.update_conversation_state(chat_id, {
            'adres': message_text,
            'aciklama_bekleniyor': True
        })
        yanit = "Belirttiğiniz adreste yaşadığınız sorunu detaylı bir şekilde açıklayınız."
        # Bot yanıtını kaydet
        self.chatbot.conversation_manager.add_message(chat_id, yanit, kimden='bot')
        self.chatbot.send_text_message(chat_id, yanit)
        
    def _benzerlik_hesapla(self, s1: str, s2: str) -> float:
        """İki string arasındaki benzerlik oranını hesaplar (0-1 arası)"""
        if len(s1) == 0 or len(s2) == 0:
            return 0.0
            
        # Levenshtein mesafesi hesaplama
        distances = {}
        for i in range(-1, len(s1)):
            distances[(i, -1)] = i + 1
        for j in range(-1, len(s2)):
            distances[(-1, j)] = j + 1
            
        for i in range(len(s1)):
            for j in range(len(s2)):
                if s1[i] == s2[j]:
                    distances[(i, j)] = distances[(i - 1, j - 1)]
                else:
                    distances[(i, j)] = min(distances[(i - 1, j)], 
                                          distances[(i, j - 1)],
                                          distances[(i - 1, j - 1)]) + 1
                                          
        # Benzerlik oranı hesaplama
        max_length = max(len(s1), len(s2))
        if max_length == 0:
            return 1.0
        return 1 - (distances[(len(s1) - 1, len(s2) - 1)] / max_length)

    def _karsilama_mesaji_mi(self, message_text: str) -> bool:
        """Karşılama mesajı olup olmadığını kontrol eder"""
        # Temel karşılama kelimeleri
        karsilama_kelimeleri = ["merhaba", "selam", "selamun", "hi", "hello", "selamlar"]
        
        # Mesajı temizle ve kelimelere ayır
        mesaj = ''.join(c.lower() for c in message_text if c.isalnum() or c.isspace())
        kelimeler = mesaj.split()
        
        # Her kelime için benzerlik kontrolü
        for kelime in kelimeler:
            for karsilama in karsilama_kelimeleri:
                if self._benzerlik_hesapla(kelime, karsilama) > 0.75:  # %75 benzerlik eşiği
                    return True
        return False
        
    def _tesekkur_mesaji_mi(self, message_text: str) -> bool:
        """Teşekkür mesajı olup olmadığını kontrol eder"""
        # Temel teşekkür kelimeleri
        tesekkur_kelimeleri = ["teşekkür", "sağol", "eyvallah", "teşekkürler", "sağolasın"]
        
        # Mesajı temizle ve kelimelere ayır
        mesaj = ''.join(c.lower() for c in message_text if c.isalnum() or c.isspace())
        kelimeler = mesaj.split()
        
        # Her kelime için benzerlik kontrolü
        for kelime in kelimeler:
            for tesekkur in tesekkur_kelimeleri:
                if self._benzerlik_hesapla(kelime, tesekkur) > 0.75:  # %75 benzerlik eşiği
                    return True
        return False
        
    def _gule_gule_mesaji_mi(self, message_text: str) -> bool:
        """Güle güle mesajı olup olmadığını kontrol eder"""
        # Temel güle güle kalıpları
        gule_gule_kaliplari = [
            "güle güle",
            "hoşça kal",
            "görüşürüz",
            "iyi günler",
            "iyi akşamlar",
            "bay bay",
            "bye",
            "by by"
        ]
        
        # Mesajı temizle
        mesaj = ''.join(c.lower() for c in message_text if c.isalnum() or c.isspace())
        
        # Hem tam mesaj hem de kelime bazlı kontrol
        for kalip in gule_gule_kaliplari:
            temiz_kalip = ''.join(c.lower() for c in kalip if c.isalnum() or c.isspace())
            if self._benzerlik_hesapla(mesaj, temiz_kalip) > 0.75:  # %75 benzerlik eşiği
                return True
                
        return False
        
    def _karsilama_mesaji_isle(self, chat_id: str) -> None:
        """Karşılama mesajını işler"""
        print("Yeni konuşma başlatılıyor...")
        # Eğer aktif konuşma yoksa yeni konuşma başlat
        if not self.chatbot.conversation_manager.get_conversation_state(chat_id):
            self.chatbot.conversation_manager.create_conversation(chat_id)
        karsilama_metni = "Merhaba👋 X Belediyesi'nin yapay zeka robotuyum. Sizlere yardımcı olacağım. 😊"
        # Karşılama mesajını kaydet
        self.chatbot.conversation_manager.add_message(chat_id, karsilama_metni, kimden='bot')
        self.chatbot.send_text_message(chat_id, karsilama_metni)
        karsilama_butonlari = self.chatbot.karsilama_butonlari_olustur(chat_id)
        self.chatbot.send_interactive_message(chat_id, karsilama_butonlari)
        
    def _tesekkur_mesaji_isle(self, chat_id: str) -> None:
        """Teşekkür mesajını işler"""
        print("Teşekkür mesajı alındı")
        yanit = "Rica ederim 😊"
        self.chatbot.conversation_manager.add_message(chat_id, yanit, kimden='bot')
        self.chatbot.send_text_message(chat_id, yanit)
        
    def _gule_gule_mesaji_isle(self, chat_id: str) -> None:
        """Güle güle mesajını işler"""
        print("Güle güle mesajı alındı")
        yanit = "İyi günler dilerim 👋 Tekrar görüşmek üzere!"
        self.chatbot.conversation_manager.add_message(chat_id, yanit, kimden='bot')
        self.chatbot.send_text_message(chat_id, yanit)
        self.chatbot.conversation_manager.complete_conversation(chat_id)
        
    def _anlamli_mesaj_isle(self, message_text: str, chat_id: str, siniflandirma_sonucu: Any, durum: Dict[str, Any]) -> None:
        """Anlamlı mesajı işler"""
        print(f"Departman ve mesaj tipi belirlendi: {siniflandirma_sonucu.departman} - {siniflandirma_sonucu.kategori}")
        if durum.get('status') != 'active':
            # Yeni konuşma başlat
            self.chatbot.conversation_manager.create_conversation(chat_id)

        # Konuşma durumunu güncelle
        self.chatbot.conversation_manager.update_conversation_state(chat_id, {
            'son_departman': siniflandirma_sonucu.departman,
            'son_kategori': siniflandirma_sonucu.kategori,
            'aciklama': message_text,
            'adres_bekleniyor': True
        })
        yanit = "📍Konu hakkında sizlere destek olabilmemiz adına lütfen adres yazınız veya konumunuzu paylaşınız."
        self.chatbot.send_text_message(chat_id, yanit)
        
    def _mevcut_durum_kontrol_isle(self, message_text: str, chat_id: str, durum: Dict[str, Any]) -> None:
        """Mevcut durum kontrolünü işler"""
        # Eğer adres bekleniyorsa
        if durum.get('adres_bekleniyor') == True and self.chatbot.belediye_bot.adres_kontrol(message_text):
            print("Adres alındı, talep tamamlanıyor")
            self._talep_tamamla(chat_id, durum, message_text)
            return True
            
        # Açıklama bekleniyorsa
        elif durum.get('aciklama_bekleniyor') == True:
            print("Açıklama alındı, adres isteniyor")
            self.chatbot.conversation_manager.update_conversation_state(chat_id, {
                'aciklama': message_text,
                'aciklama_bekleniyor': False,
                'adres_bekleniyor': True
            })
            yanit = "📍Konu hakkında sizlere destek olabilmemiz adına lütfen adres yazınız veya konumunuzu paylaşınız."
            self.chatbot.send_text_message(chat_id, yanit)
            return True
        return False
            
    def _mesaj_tipi_secimi_isle(self, button_title: str, chat_id: str) -> None:
        """Mesaj tipi seçimini işler"""
        print(f"Mesaj tipi seçildi: {button_title}")
        self.chatbot.conversation_manager.update_conversation_state(chat_id, {
            'son_kategori': button_title.lower()
        })
        # Buton seçimini kaydet
        self.chatbot.conversation_manager.add_message(chat_id, button_title, kimden='kullanıcı')
        departman_butonlari = self.chatbot.departman_butonlari_olustur(chat_id, button_title)
        self.chatbot.send_interactive_message(chat_id, departman_butonlari)
        
    def _departman_secimi_isle(self, button_title: str, chat_id: str) -> None:
        """Departman seçimini işler"""
        print(f"Departman seçildi: {button_title}")
        durum = self.chatbot.conversation_manager.get_conversation_state(chat_id)
        kategori = durum.get('son_kategori', MesajTipi.BILGI.value)
        
        # Departman seçimini kaydet
        self.chatbot.conversation_manager.add_message(chat_id, button_title, kimden='kullanıcı')
        
        self.chatbot.conversation_manager.update_conversation_state(chat_id, {
            'son_departman': button_title,
            'aciklama_bekleniyor': True
        })
        
        yanit = f"{button_title} departmanı ile ilgili {kategori}inizi detaylı bir şekilde açıklayınız."
        # Bot yanıtını kaydet
        self.chatbot.conversation_manager.add_message(chat_id, yanit, kimden='bot')
        self.chatbot.send_text_message(chat_id, yanit)
        
    def _talep_tamamla(self, chat_id: str, durum: Dict[str, Any], adres: Optional[str] = None) -> None:
        """Talebi tamamlar"""
        yanit = f"{durum.get('son_departman')} departmanına {durum.get('son_kategori')} talebiniz alınmıştır."
        if adres:
            yanit += f"\nAdres: {adres}"
        if durum.get('fotograflar'):
            yanit += f"\nEklenen Fotoğraf Sayısı: {len(durum.get('fotograflar'))}"
        yanit += "\nEkiplerimiz en kısa sürede ilgilenicek ve tarafınıza geri dönüş yapacaktır."
        self.chatbot.send_text_message(chat_id, yanit)
        self.chatbot.conversation_manager.complete_conversation(chat_id)
        
    def _konum_ile_talep_tamamla(self, chat_id: str, durum: Dict[str, Any], konum_str: str) -> None:
        """Konum ile talebi tamamlar"""
        yanit = f"{durum.get('son_departman')} departmanına {durum.get('son_kategori')} talebiniz alınmıştır."
        if durum.get('fotograflar'):
            yanit += f"\nEklenen Fotoğraf Sayısı: {len(durum.get('fotograflar'))}"
        ##yanit += f"\nKonum: {konum_str}"
        yanit += "\nEkiplerimiz en kısa sürede ilgilenicek ve tarafınıza geri dönüş yapacaktır."
        self.chatbot.send_text_message(chat_id, yanit)
        self.chatbot.conversation_manager.complete_conversation(chat_id)
        
    def _fotograf_ile_talep_tamamla(self, chat_id: str, durum: Dict[str, Any]) -> None:
        """Fotoğraf ile talebi tamamlar"""
        yanit = f"{durum.get('son_departman')} departmanına {durum.get('son_kategori')} talebiniz alınmıştır."
        yanit += f"\nEklenen Fotoğraf Sayısı: {len(durum.get('fotograflar'))}"
        yanit += "\nEkiplerimiz en kısa sürede ilgilenicek ve tarafınıza geri dönüş yapacaktır."
        self.chatbot.send_text_message(chat_id, yanit)
        self.chatbot.conversation_manager.complete_conversation(chat_id)

app = Flask(__name__)
CORS(app)
chatbot = BelediyeChatbot()
webhook_isleyici = WebhookIsleyici(chatbot)

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/webhook/messages', methods=['POST'])
@app.route('/webhook', methods=['POST'])
def webhook():
    try:
        print("\n=== Webhook İsteği Başladı ===")
        data = request.json
        print(f"Gelen webhook verisi: {data}")
        
        if 'messages' not in data:
            return jsonify({"status": "error", "message": "Invalid webhook data"}), 400
            
        for message in data['messages']:
            webhook_isleyici.mesaj_isle(message)
            
        return jsonify({"status": "success"}), 200
        
    except Exception as e:
        print(f"Webhook işleme hatası: {e}")
        return jsonify({"status": "error", "message": str(e)}), 500

@app.route('/webhook', methods=['GET'])
def verify_webhook():
    # Webhook doğrulama
    mode = request.args.get('hub.mode')
    token = request.args.get('hub.verify_token')
    challenge = request.args.get('hub.challenge')
    
    if mode and token:
        if mode == 'subscribe' and token == os.environ.get('WHAPI_TOKEN'):
            print('Webhook doğrulandı!')
            return challenge
        else:
            return 'Forbidden', 403
            
    return 'Bad Request', 400

if __name__ == '__main__':
    app.run(debug=True, port=8080) 