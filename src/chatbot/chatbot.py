from src.config.templates import YANIT_SABLONLARI
from src.models.conversation import ConversationManager
from src.models.nlp_model import TurkceNLP
from datetime import datetime
import os
import requests
import json
from typing import Dict, List, Optional, Union, Any
from dataclasses import dataclass
from enum import Enum

class MesajTipi(Enum):
    """Mesaj tiplerini tanımlar"""
    SIKAYET = "şikayet"
    TALEP = "talep"
    BILGI = "bilgi isteme"

class Departman(Enum):
    """Departman tiplerini tanımlar"""
    TEMIZLIK = "Temizlik İşleri"
    PARK = "Park ve Bahçeler"
    FEN = "Fen İşleri"
    ZABITA = "Zabıta"
    SU = "Su ve Kanalizasyon"
    VETERINER = "Veteriner İşleri"
    DIGER = "null"

@dataclass
class SınıflandırmaSonucu:
    """Mesaj sınıflandırma sonucunu tutar"""
    mesaj: str
    departman: str
    kategori: str
    tarih: str
    ai_siniflandirma: bool
    hata: Optional[str] = None

class BelediyeChatbot:
    def __init__(self):
        """Chatbot'u başlatır"""
        self.conversation_manager = ConversationManager()
        self.nlp_model = TurkceNLP()
        
        # WhatsApp API ayarları
        self.whapi_base_url: str = os.environ.get('WHAPI_BASE_URL', '')
        self.whapi_token: str = os.environ.get('WHAPI_TOKEN', '')
        
        # AI sınıflandırma sonuçlarını kaydetmek için
        self.ai_sonuclar: List[SınıflandırmaSonucu] = []
        
        # Etiketleri yükle
        self.kategori_labels = self._load_labels('models/kategori_labels.json')
        self.departman_labels = self._load_labels('models/departman_labels.json')
        
    def _load_labels(self, file_path: str) -> Dict[str, Any]:
        """JSON etiket dosyasını yükler"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            print(f"Etiket dosyası yüklenirken hata: {e}")
            return {}
            
    def karsilama_butonlari_olustur(self, user_id: str) -> Dict[str, Any]:
        """Karşılama butonlarını oluşturur"""
        buttons = []
        for kategori_id, kategori in self.kategori_labels['id_to_kategori'].items():
            buttons.append({
                "type": "quick_reply",
                "title": kategori,
                "id": f"{kategori.lower()}_button"
            })
        
        return {
            "to": user_id,
            "type": "button",
            "body": {
                "text": "Lütfen hangi konuda destek almak istediğinizi seçiniz."
            },
            "action": {
                "buttons": buttons
            }
        }
        
    def departman_butonlari_olustur(self, user_id: str, mesaj_tipi: str) -> Dict[str, Any]:
        """Departman butonlarını oluşturur"""
        buttons = []
        for departman_id, departman in self.departman_labels['id_to_departman'].items():
            buttons.append({
                "type": "quick_reply",
                "title": departman,
                "id": f"{departman.lower().replace(' ', '_')}_button"
            })
        
        return {
            "to": user_id,
            "type": "button",
            "body": {
                "text": f"{mesaj_tipi} hangi departmanımız ile ilgili?"
            },
            "action": {
                "buttons": buttons
            }
        }
        
    def mesaj_siniflandir(self, mesaj: str) -> SınıflandırmaSonucu:
        """Mesajı sınıflandırır ve sonucu döndürür"""
        try:
            # NLP modeli ile sınıflandır
            departman, kategori = self.nlp_model.mesaj_siniflandir(mesaj)
            
            # Sonucu oluştur
            sonuc = SınıflandırmaSonucu(
                mesaj=mesaj,
                departman=departman,
                kategori=kategori,
                tarih=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                ai_siniflandirma=False
            )
            
            # AI sınıflandırma sonucunu kaydet
            self.ai_sonuclar.append(sonuc)
            
            return sonuc
            
        except Exception as e:
            print(f"Mesaj sınıflandırma hatası: {e}")
            return SınıflandırmaSonucu(
                mesaj=mesaj,
                departman=Departman.DIGER.value,
                kategori=MesajTipi.BILGI.value,
                tarih=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                ai_siniflandirma=False,
                hata=str(e)
            )
            
    def yanit_olustur(self, mesaj: str, departman: str, kategori: str) -> str:
        """Mesaja uygun yanıt oluşturur"""
        # Departman adını küçük harfe çevir ve boşlukları alt çizgi ile değiştir
        departman_key = departman.lower().replace(" ", "_")
        
        # Kategori adını küçük harfe çevir
        kategori_key = kategori.lower()
        
        # Yanıt şablonunu seç
        if kategori_key in YANIT_SABLONLARI:
            if departman_key in YANIT_SABLONLARI[kategori_key]:
                yanit = YANIT_SABLONLARI[kategori_key][departman_key].format(departman=departman)
            else:
                yanit = YANIT_SABLONLARI[kategori_key]["genel"].format(departman=departman)
        else:
            yanit = YANIT_SABLONLARI[MesajTipi.BILGI.value]["genel"].format(departman=departman)
            
        return yanit
        
    def send_text_message(self, user_id: str, text: str) -> bool:
        """WhatsApp üzerinden metin mesajı gönderir"""
        if not self.whapi_base_url or not self.whapi_token:
            print("WhatsApp API ayarları eksik, mesaj gönderilemedi.")
            return False
            
        try:
            # @ işaretinden önceki kısmı al
            to_number = user_id.split('@')[0] if '@' in user_id else user_id
            
            headers = {
                "Authorization": f"Bearer {self.whapi_token}",
                "Content-Type": "application/json",
                "Accept": "application/json"
            }
            
            url = f"{self.whapi_base_url}/messages/text"
            
            payload = {
                "to": to_number,
                "body": text,
                "preview_url": True
            }
            
            print(f"Gönderilecek payload: {payload}")
            print(f"URL: {url}")
            print(f"Headers: {headers}")
            
            response = requests.post(url, headers=headers, json=payload)
            print(f"Mesaj gönderme status code: {response.status_code}")
            print(f"Mesaj gönderme yanıtı: {response.text}")
            response.raise_for_status()
            return True
                
        except Exception as e:
            print(f"Mesaj gönderme hatası: {e}")
            return False
            
    def send_interactive_message(self, user_id: str, interactive_data: Dict[str, Any]) -> bool:
        """WhatsApp üzerinden interaktif mesaj gönderir"""
        if not self.whapi_base_url or not self.whapi_token:
            print("WhatsApp API ayarları eksik, mesaj gönderilemedi.")
            return False
            
        try:
            # @ işaretinden önceki kısmı al
            to_number = user_id.split('@')[0] if '@' in user_id else user_id
            
            headers = {
                "Authorization": f"Bearer {self.whapi_token}",
                "Content-Type": "application/json",
                "Accept": "application/json"
            }
            
            url = f"{self.whapi_base_url}/messages/interactive"
            
            # interactive_data'yı düzenle
            message_data = interactive_data.copy()
            message_data["to"] = to_number
            if "preview_url" not in message_data:
                message_data["preview_url"] = True
            
            print(f"Gönderilecek payload: {message_data}")
            print(f"URL: {url}")
            print(f"Headers: {headers}")
            
            response = requests.post(url, headers=headers, json=message_data)
            print(f"İnteraktif mesaj gönderme status code: {response.status_code}")
            print(f"İnteraktif mesaj gönderme yanıtı: {response.text}")
            response.raise_for_status()
            return True
                
        except Exception as e:
            print(f"İnteraktif mesaj gönderme hatası: {e}")
            return False
            
    def send_message(self, message_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """WhatsApp üzerinden genel mesaj gönderir"""
        print(f"Mesaj gönderiliyor - Alıcı: {message_data.get('to')}")
        
        # @ işaretinden önceki kısmı al
        to_number = message_data['to'].split('@')[0] if '@' in message_data['to'] else message_data['to']
        message_data['to'] = to_number
        
        headers = {
            "Authorization": f"Bearer {self.whapi_token}",
            "Content-Type": "application/json",
            "Accept": "application/json"
        }
        
        url = f"{self.whapi_base_url}/messages/{message_data.get('type', 'text')}"
        
        print(f"Gönderilecek payload: {message_data}")
        print(f"URL: {url}")
        print(f"Headers: {headers}")
        
        try:
            response = requests.post(url, headers=headers, json=message_data)
            print(f"Mesaj gönderme status code: {response.status_code}")
            print(f"Mesaj gönderme yanıtı: {response.text}")
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"Mesaj gönderme hatası: {e}")
            return None
            
    def ai_sonuclari_kaydet(self, dosya_adi: str = "ai_sonuclar.json") -> bool:
        """AI sınıflandırma sonuçlarını JSON dosyasına kaydeder"""
        try:
            with open(dosya_adi, "w", encoding="utf-8") as f:
                json.dump([vars(sonuc) for sonuc in self.ai_sonuclar], f, ensure_ascii=False, indent=4)
            print(f"AI sınıflandırma sonuçları {dosya_adi} dosyasına kaydedildi.")
            return True
        except Exception as e:
            print(f"AI sınıflandırma sonuçları kaydedilirken hata oluştu: {e}")
            return False

    def mesaj_isle(self, mesaj: str, user_id: str) -> Union[str, Dict[str, Any]]:
        """Gelen mesajı işler ve uygun yanıtı döndürür"""
        print("\n=== Mesaj İşleme Başladı ===")
        print(f"Gelen mesaj: {mesaj}")
        
        # Mesajı geçmişe ekle    
        self.conversation_manager.add_message(user_id, mesaj, "kullanıcı")
        
        # NLP modeli ile mesajı sınıflandır
        print("\n--- Mesaj Sınıflandırma Başladı ---")
        siniflandirma_sonucu = self.mesaj_siniflandir(mesaj)
        departman = siniflandirma_sonucu.departman
        kategori = siniflandirma_sonucu.kategori
        print(f"\nSınıflandırma sonucu - Departman: {departman}, Kategori: {kategori}")
        
        # Açıklama yeterli mi kontrol et
        print("\n--- Mesaj Anlamlılık Kontrolü ---")
        aciklama_yeterli = self.nlp_model.aciklama_yeterli(mesaj)
        print(f"Açıklama yeterli mi: {aciklama_yeterli}")
        
        # Konuşma durumunu kontrol et
        print("\n--- Konuşma Durumu Kontrolü ---")
        conversation_state = self.conversation_manager.get_conversation_state(user_id)
        print(f"Mevcut konuşma durumu: {conversation_state}")
        
        # Adres bekleniyor kontrolü
        if conversation_state and conversation_state.get('adres_bekleniyor', False):
            print("Adres bekleniyor durumu tespit edildi")
            departman = conversation_state.get('son_departman', departman)
            kategori = conversation_state.get('son_kategori', kategori)
            aciklama = conversation_state.get('aciklama', '')
            
            # Adres formatı kontrolü
            if not self.nlp_model.adres_kontrol(mesaj):
                print("Geçersiz adres formatı")
                yanit = "Lütfen geçerli bir adres giriniz. Örnek: Mahalle adı, sokak adı, bina no gibi."
                self.conversation_manager.add_message(user_id, yanit, "sistem")
                return yanit
            
            print("Geçerli adres alındı, talep tamamlanıyor")
            yanit = f"{departman} departmanına {kategori} talebiniz alınmıştır.\nKonu: {aciklama}\nAdres: {mesaj}\nEn kısa sürede ilgilenilecektir."
            
            # Konuşmayı tamamla
            self.conversation_manager.update_conversation_state(user_id, {
                'adres_bekleniyor': False,
                'tamamlandi': True
            })
            self.conversation_manager.add_message(user_id, yanit, "sistem")
            return yanit
        
        # Buton yanıtlarını kontrol et
        if mesaj in ["Şikayet", "Talep", "Öneri"]:
            print("Buton yanıtı tespit edildi")
            # Mesaj tipini güncelle
            mesaj_tipi = mesaj.lower()
            self.conversation_manager.update_conversation_state(user_id, {
                'son_mesaj_tipi': mesaj_tipi,
                'tamamlandi': False
            })
            
            # Departman listesini gönder
            return self.departman_butonlari_olustur(user_id, mesaj_tipi)
            
        # Departman buton yanıtlarını kontrol et
        departman_map = {
            'ListV3:temizlik_button': 'Temizlik İşleri',
            'ListV3:park_bahce_button': 'Park ve Bahçeler',
            'ListV3:fen_isleri_button': 'Fen İşleri',
            'ListV3:zabita_button': 'Zabıta',
            'ListV3:su_kanalizasyon_button': 'Su ve Kanalizasyon',
            'ListV3:diger_button': 'Diğer'
        }
        
        if mesaj in departman_map.keys():
            print("Departman seçimi tespit edildi")
            departman = departman_map[mesaj]
            mesaj_tipi = conversation_state.get('son_mesaj_tipi', 'bilgi isteme')
            
            # Departmanı güncelle
            self.conversation_manager.update_conversation_state(user_id, {
                'son_departman': departman,
                'aciklama_bekleniyor': True,
                'tamamlandi': False
            })
            
            # Detay isteyen mesaj gönder
            yanit = f"{departman} departmanı ile ilgili {mesaj_tipi}inizi dinliyorum. Lütfen detaylı bir şekilde açıklayınız."
            self.conversation_manager.add_message(user_id, yanit, "sistem")
            return yanit
            
        # Açıklama bekleniyor kontrolü
        if conversation_state and conversation_state.get('aciklama_bekleniyor', False):
            print("Açıklama bekleniyor durumu tespit edildi")
            departman = conversation_state.get('son_departman', departman)
            kategori = conversation_state.get('son_kategori', kategori)
            
            # Açıklama yeterli mi kontrol et
            if not self.nlp_model.aciklama_yeterli(mesaj):
                print("Yetersiz açıklama")
                yanit = "Lütfen daha detaylı bir açıklama yapınız."
                self.conversation_manager.add_message(user_id, yanit, "sistem")
                return yanit
            
            print("Yeterli açıklama alındı")
            # Açıklamayı kaydet
            self.conversation_manager.update_conversation_state(user_id, {
                'aciklama': mesaj,
                'aciklama_bekleniyor': False
            })
            
            # Şikayet ve talep için adres iste
            if kategori in [MesajTipi.SIKAYET.value, MesajTipi.TALEP.value]:
                print("Şikayet/Talep için adres isteniyor")
                self.conversation_manager.update_conversation_state(user_id, {
                    'adres_bekleniyor': True
                })
                yanit = "Konu hakkında sizlere destek olabilmemiz adına lütfen adres yazınız"
                self.conversation_manager.add_message(user_id, yanit, "sistem")
                return yanit
            else:
                print("Öneri/Bilgi alındı, tamamlanıyor")
                # Öneri için direkt tamamla
                yanit = f"{departman} departmanına {kategori}niz alınmıştır.\nKonu: {mesaj}\nEn kısa sürede değerlendirilecektir."
                self.conversation_manager.update_conversation_state(user_id, {
                    'tamamlandi': True
                })
                self.conversation_manager.add_message(user_id, yanit, "sistem")
                return yanit
        
        # Eğer mesaj anlamlıysa ve açıklama yeterliyse
        if aciklama_yeterli:
            print("\n--- Anlamlı Mesaj İşleniyor ---")
            # Mesaj tipini ve departmanı güncelle
            self.conversation_manager.update_conversation_state(user_id, {
                'son_kategori': kategori,
                'son_departman': departman,
                'aciklama': mesaj,
                'tamamlandi': False
            })
            print("Konuşma durumu güncellendi")
            
            # Şikayet ve talep için adres iste
            if kategori in [MesajTipi.SIKAYET.value, MesajTipi.TALEP.value]:
                print("Şikayet/Talep için adres isteniyor")
                self.conversation_manager.update_conversation_state(user_id, {
                    'adres_bekleniyor': True
                })
                yanit = "Konu hakkında sizlere destek olabilmemiz adına lütfen adres yazınız"
                self.conversation_manager.add_message(user_id, yanit, "sistem")
                return yanit
            else:
                print("Öneri/Bilgi alındı, tamamlanıyor")
                # Öneri için direkt tamamla
                yanit = f"{departman} departmanına {kategori}niz alınmıştır.\nKonu: {mesaj}\nEn kısa sürede değerlendirilecektir."
                self.conversation_manager.update_conversation_state(user_id, {
                    'tamamlandi': True
                })
                self.conversation_manager.add_message(user_id, yanit, "sistem")
                return yanit
        
        print("\n--- Karşılama Menüsü Gönderiliyor ---")
        print("Sebep: Mesaj anlamlı değil veya özel durum tespit edilemedi")
        # Mesaj anlamlı değilse karşılama menüsü gönder
        karsilama_metni = "Merhaba👋 X Belediyesi'nin yapay zeka robotuyum. Sizlere yardımcı olacağım. 😊"
        self.conversation_manager.add_message(user_id, karsilama_metni, "sistem")
        return karsilama_metni

    def son_mesajlar(self, user_id: str, adet: int = 5) -> List[Dict[str, Any]]:
        """Son mesajları getirir"""
        return self.conversation_manager.get_conversation_history(user_id, adet) 