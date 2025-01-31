from src.config.templates import YANIT_SABLONLARI
from src.models.conversation import ConversationManager
from src.models.nlp_model import TurkceNLP
from datetime import datetime
import os
import requests

class BelediyeChatbot:
    def __init__(self):
        """Chatbot'u başlatır"""
        self.conversation_manager = ConversationManager()
        self.nlp_model = TurkceNLP()
        
        # WhatsApp API ayarları
        self.whapi_base_url = os.environ.get('WHAPI_BASE_URL')
        self.whapi_token = os.environ.get('WHAPI_TOKEN')
        
        # Departman anahtar kelimeleri
        self.departman_anahtar_kelimeleri = {
            'Temizlik İşleri': ['çöp', 'temizlik', 'süpürme', 'atık', 'pis', 'kirli', 'koku', 'temiz', 'çöpler', 'pislik'],
            'Park ve Bahçeler': ['park', 'bahçe', 'ağaç', 'yeşil alan', 'çim', 'oyun parkı', 'bank', 'oturma', 'parklar', 'çocuk parkı'],
            'Fen İşleri': ['yol', 'kaldırım', 'asfalt', 'lamba', 'ışık', 'sokak lambası', 'bozuk', 'çukur', 'tamir', 'yollar', 'sokak lambaları', 'aydınlatma'],
            'Zabıta': ['seyyar', 'satıcı', 'işgal', 'gürültü', 'dilenci', 'rahatsızlık', 'kavga', 'düzen', 'seyyar satıcı'],
            'Su ve Kanalizasyon': ['su', 'kanalizasyon', 'rögar', 'kanal', 'tıkanma', 'kesinti', 'patlak', 'taşma', 'su kesintisi']
        }
        
        # Mesaj tipi anahtar kelimeleri
        self.mesaj_tipi_anahtar_kelimeleri = {
            'şikayet': ['bozuk', 'arıza', 'sorun', 'problem', 'kötü', 'yetersiz', 'eksik', 'pis', 'kirli', 'rahatsız', 'yok', 'çalışmıyor', 'yapılmıyor', 'berbat', 'rezalet', 'yanmıyor'],
            'talep': ['istiyorum', 'rica', 'yapılması', 'lazım', 'gerek', 'ihtiyaç', 'lütfen', 'yapılsın', 'konulsun', 'istek', 'yapılmalı', 'istiyoruz', 'olsun', 'yapın'],
            'öneri': ['önerim', 'öneri', 'yapılabilir', 'daha iyi', 'şöyle olsa', 'keşke', 'güzel olur', 'yapılsa', 'olsa', 'öneriyorum']
        }
        
    def karsilama_butonlari_olustur(self, user_id):
        """Karşılama butonlarını oluşturur"""
        return {
            "to": user_id,
            "type": "list",
            "body": {
                "text": "Lütfen hangi konuda destek almak istediğinizi seçiniz."
            },
            "action": {
                "list": {
                    "sections": [
                        {
                            "title": "Destek Türü",
                            "rows": [
                                {
                                    "id": "sikayet_button",
                                    "title": "Şikayet"
                                },
                                {
                                    "id": "talep_button",
                                    "title": "Talep"
                                },
                                {
                                    "id": "oneri_button",
                                    "title": "Öneri"
                                }
                            ]
                        }
                    ],
                    "label": "Seçmek için tıklayınız"
                }
            }
        }
        
    def mesaj_analiz_et(self, mesaj):
        print("\nMesaj sınıflandırılıyor:", mesaj.lower())
        mesaj_lower = mesaj.lower()
        
        # Departman puanlama
        departman_puanlar = {departman: 0 for departman in self.departman_anahtar_kelimeleri.keys()}
        for departman, kelimeler in self.departman_anahtar_kelimeleri.items():
            for kelime in kelimeler:
                if kelime in mesaj_lower:
                    departman_puanlar[departman] += 3  # Temel puan artırıldı
                    # Eğer tam kelime eşleşmesi varsa ekstra puan
                    if kelime in mesaj_lower.split():
                        departman_puanlar[departman] += 2  # Tam eşleşme puanı artırıldı
                    print(f"Departman: {departman}, Skor: {departman_puanlar[departman]}")

        # Mesaj tipi puanlama
        mesaj_tipi_puanlar = {tip: 0 for tip in self.mesaj_tipi_anahtar_kelimeleri.keys()}
        for tip, kelimeler in self.mesaj_tipi_anahtar_kelimeleri.items():
            for kelime in kelimeler:
                if kelime in mesaj_lower:
                    mesaj_tipi_puanlar[tip] += 3  # Temel puan artırıldı
                    if kelime in mesaj_lower.split():
                        mesaj_tipi_puanlar[tip] += 2  # Tam eşleşme puanı artırıldı
                    print(f"Mesaj tipi: {tip}, Skor: {mesaj_tipi_puanlar[tip]}")

        # En yüksek puanlı departman ve mesaj tipini seç
        en_yuksek_departman_puan = max(departman_puanlar.values())
        secilen_departman = 'Bilinmiyor'
        if en_yuksek_departman_puan > 0:
            secilen_departman = max(departman_puanlar.items(), key=lambda x: x[1])[0]
        print(f"Seçilen departman: {secilen_departman}")

        en_yuksek_mesaj_tipi_puan = max(mesaj_tipi_puanlar.values())
        secilen_mesaj_tipi = 'bilgi isteme'
        if en_yuksek_mesaj_tipi_puan > 0:
            secilen_mesaj_tipi = max(mesaj_tipi_puanlar.items(), key=lambda x: x[1])[0]
        print(f"Seçilen mesaj tipi: {secilen_mesaj_tipi}")

        return secilen_departman, secilen_mesaj_tipi
        
    def mesaj_isle(self, mesaj, user_id):
        """Gelen mesajı işler ve uygun yanıtı döndürür"""
        print("\n=== Mesaj İşleme Başladı ===")
        print(f"Gelen mesaj: {mesaj}")
        
        # Mesajı geçmişe ekle    
        self.conversation_manager.add_message(user_id, mesaj, "kullanıcı")
        
        # Önce mesajı analiz et
        print("\n--- Mesaj Analizi Başladı ---")
        departman, mesaj_tipi = self.mesaj_analiz_et(mesaj)
        print(f"\nAnaliz sonucu - Departman: {departman}, Mesaj Tipi: {mesaj_tipi}")
        
        # Eğer mesaj anlamlıysa işle
        print("\n--- Mesaj Anlamlılık Kontrolü ---")
        print(f"Departman != Bilinmiyor: {departman != 'Bilinmiyor'}")
        print(f"Mesaj Tipi != bilgi isteme: {mesaj_tipi != 'bilgi isteme'}")
        aciklama_yeterli = self.nlp_model.aciklama_yeterli(mesaj)
        print(f"Açıklama yeterli mi: {aciklama_yeterli}")
        
        if departman != "Bilinmiyor" and mesaj_tipi != "bilgi isteme" and aciklama_yeterli:
            print("\n--- Anlamlı Mesaj İşleniyor ---")
            # Mesaj tipini ve departmanı güncelle
            self.conversation_manager.update_conversation_state(user_id, {
                'son_mesaj_tipi': mesaj_tipi,
                'son_departman': departman,
                'aciklama': mesaj,
                'tamamlandi': False
            })
            print("Konuşma durumu güncellendi")
            
            # Şikayet ve talep için adres iste
            if mesaj_tipi in ["şikayet", "talep"]:
                print("Şikayet/Talep için adres isteniyor")
                self.conversation_manager.update_conversation_state(user_id, {
                    'adres_bekleniyor': True
                })
                yanit = "Konu hakkında sizlere destek olabilmemiz adına lütfen adres yazınız"
                self.conversation_manager.add_message(user_id, yanit, "sistem")
                return yanit
            else:
                print("Öneri alındı, tamamlanıyor")
                # Öneri için direkt tamamla
                yanit = f"{departman} departmanına {mesaj_tipi}niz alınmıştır.\nKonu: {mesaj}\nEn kısa sürede değerlendirilecektir."
                self.conversation_manager.update_conversation_state(user_id, {
                    'tamamlandi': True
                })
                self.conversation_manager.add_message(user_id, yanit, "sistem")
                return yanit
        
        # Konuşma durumunu kontrol et
        print("\n--- Konuşma Durumu Kontrolü ---")
        conversation_state = self.conversation_manager.get_conversation_state(user_id)
        print(f"Mevcut konuşma durumu: {conversation_state}")
        
        # Adres bekleniyor kontrolü
        if conversation_state and conversation_state.get('adres_bekleniyor', False):
            print("Adres bekleniyor durumu tespit edildi")
            departman = conversation_state.get('son_departman', 'Bilinmiyor')
            mesaj_tipi = conversation_state.get('son_mesaj_tipi', 'bilgi isteme')
            aciklama = conversation_state.get('aciklama', '')
            
            # Adres formatı kontrolü
            if not self.nlp_model.adres_kontrol(mesaj):
                print("Geçersiz adres formatı")
                yanit = "Lütfen geçerli bir adres giriniz. Örnek: Mahalle adı, sokak adı, bina no gibi."
                self.conversation_manager.add_message(user_id, yanit, "sistem")
                return yanit
            
            print("Geçerli adres alındı, talep tamamlanıyor")
            yanit = f"{departman} departmanına {mesaj_tipi} talebiniz alınmıştır.\nKonu: {aciklama}\nAdres: {mesaj}\nEn kısa sürede ilgilenilecektir."
            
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
            departman = conversation_state.get('son_departman', 'Bilinmiyor')
            mesaj_tipi = conversation_state.get('son_mesaj_tipi', 'bilgi isteme')
            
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
            if mesaj_tipi in ["şikayet", "talep"]:
                print("Şikayet/Talep için adres isteniyor")
                self.conversation_manager.update_conversation_state(user_id, {
                    'adres_bekleniyor': True
                })
                yanit = "Konu hakkında sizlere destek olabilmemiz adına lütfen adres yazınız"
                self.conversation_manager.add_message(user_id, yanit, "sistem")
                return yanit
            else:
                print("Öneri alındı, tamamlanıyor")
                # Öneri için direkt tamamla
                yanit = f"{departman} departmanına {mesaj_tipi}niz alınmıştır.\nKonu: {mesaj}\nEn kısa sürede değerlendirilecektir."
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

    def son_mesajlar(self, user_id, adet=5):
        """Son mesajları getirir"""
        return self.conversation_manager.get_conversation_history(user_id, adet) 

    def departman_butonlari_olustur(self, user_id, mesaj_tipi=""):
        """Departman seçim butonlarını oluşturur"""
        return {
            "to": user_id,
            "type": "list",
            "body": {
                "text": f"{mesaj_tipi} hangi departmanımız ile ilgili?"
            },
            "action": {
                "list": {
                    "sections": [
                        {
                            "title": "Departmanlar",
                            "rows": [
                                {
                                    "id": "temizlik_button",
                                    "title": "Temizlik İşleri",
                                    "description": "Çöp toplama, sokak temizliği vb."
                                },
                                {
                                    "id": "park_bahce_button",
                                    "title": "Park ve Bahçeler",
                                    "description": "Park bakımı, ağaçlandırma vb."
                                },
                                {
                                    "id": "fen_isleri_button",
                                    "title": "Fen İşleri",
                                    "description": "Yol, kaldırım, altyapı vb."
                                },
                                {
                                    "id": "zabita_button",
                                    "title": "Zabıta",
                                    "description": "Seyyar satıcı, işgaliye vb."
                                },
                                {
                                    "id": "su_kanalizasyon_button",
                                    "title": "Su ve Kanalizasyon",
                                    "description": "Su, kanalizasyon, rögar vb."
                                },
                                {
                                    "id": "diger_button",
                                    "title": "Diğer"
                                }
                            ]
                        }
                    ],
                    "label": "Seçmek için tıklayınız"
                }
            }
        }

    def send_text_message(self, to_number, message):
        """WhatsApp üzerinden metin mesajı gönderir"""
        print(f"Metin mesajı gönderiliyor - Alıcı: {to_number}, Mesaj: {message}")
        
        # @ işaretinden önceki kısmı al
        to_number = to_number.split('@')[0] if '@' in to_number else to_number
        
        headers = {
            "Authorization": f"Bearer {self.whapi_token}",
            "Content-Type": "application/json",
            "Accept": "application/json"
        }
        
        url = f"{self.whapi_base_url}/messages/text"
        
        payload = {
            "to": to_number,
            "body": message,
            "preview_url": True
        }
        
        print(f"Gönderilecek payload: {payload}")
        print(f"URL: {url}")
        print(f"Headers: {headers}")
        
        try:
            response = requests.post(url, headers=headers, json=payload)
            print(f"Mesaj gönderme status code: {response.status_code}")
            print(f"Mesaj gönderme yanıtı: {response.text}")
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"Mesaj gönderme hatası: {e}")
            return None

    def send_interactive_message(self, to_number, message_data):
        """WhatsApp üzerinden interaktif mesaj gönderir"""
        print(f"İnteraktif mesaj gönderiliyor - Alıcı: {to_number}")
        
        # @ işaretinden önceki kısmı al
        to_number = to_number.split('@')[0] if '@' in to_number else to_number
        
        headers = {
            "Authorization": f"Bearer {self.whapi_token}",
            "Content-Type": "application/json",
            "Accept": "application/json"
        }
        
        url = f"{self.whapi_base_url}/messages/interactive"
        
        # message_data'yı düzenle
        message_data["to"] = to_number
        if "preview_url" not in message_data:
            message_data["preview_url"] = True
        
        print(f"Gönderilecek payload: {message_data}")
        print(f"URL: {url}")
        print(f"Headers: {headers}")
        
        try:
            response = requests.post(url, headers=headers, json=message_data)
            print(f"İnteraktif mesaj gönderme status code: {response.status_code}")
            print(f"İnteraktif mesaj gönderme yanıtı: {response.text}")
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"İnteraktif mesaj gönderme hatası: {e}")
            return None

    def send_message(self, message_data):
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