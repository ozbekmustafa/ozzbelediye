from src.models.conversation import ConversationManager
from src.models.ai_agent import BelediyeAgent
from datetime import datetime
import os
import requests
import json
from typing import Dict, List, Optional, Union, Any
from enum import Enum

class MesajTipi(Enum):
    """Mesaj tiplerini tanımlar"""
    SIKAYET = "şikayet"
    TALEP = "talep"
    ONERI = "öneri"
    BILGI = "bilgi isteme"
    REPLY = "reply" 


class MesajTuru(Enum):
    """Mesaj türlerini tanımlar (App.py için gerekli olabilir)"""
    TEXT = "text"
    IMAGE = "image"
    LOCATION = "location"
    INTERACTIVE = "interactive"
    BUTTON = "button"
    REPLY = "reply"

class BelediyeChatbot:
    def __init__(self):
        """Chatbot'u başlatır (Pure LLM Version)"""
        self.conversation_manager = ConversationManager()
        self.agent = BelediyeAgent()
        
        # WhatsApp API ayarları
        self.whapi_base_url: str = os.environ.get('WHAPI_BASE_URL', '')
        self.whapi_token: str = os.environ.get('WHAPI_TOKEN', '')

    def send_text_message(self, user_id: str, text: str) -> bool:
        """WhatsApp üzerinden metin mesajı gönderir"""
        # Test modu: mesajları dosyaya logla
        if os.environ.get('TEST_MODE') == '1':
            try:
                os.makedirs('logs', exist_ok=True)
                with open('logs/test_messages.log', 'a', encoding='utf-8') as f:
                    f.write(json.dumps({
                        'type': 'text',
                        'to': user_id,
                        'body': text,
                        'timestamp': datetime.utcnow().isoformat()
                    }, ensure_ascii=False) + "\n")
                print(f"[TEST_MODE] Text logged for {user_id}: {text}")
                return True
            except Exception as e:
                print(f"[TEST_MODE] Log hatası: {e}")
                return False

        if not self.whapi_base_url or not self.whapi_token:
            print("WhatsApp API ayarları eksik, mesaj gönderilemedi.")
            return False
            
        try:
            to_number = user_id.split('@')[0] if '@' in user_id else user_id
            
            headers = {
                "Authorization": f"Bearer {self.whapi_token}",
                "Content-Type": "application/json",
                "Accept": "application/json"
            }
            
            url = f"{self.whapi_base_url}/messages/text"
            payload = {"to": to_number, "body": text, "preview_url": True}
            
            response = requests.post(url, headers=headers, json=payload)
            response.raise_for_status()
            return True
                
        except Exception as e:
            print(f"Mesaj gönderme hatası: {e}")
            return False

    def send_interactive_message(self, user_id: str, interactive_data: Dict[str, Any]) -> bool:
        """WhatsApp üzerinden interaktif mesaj gönderir"""
        if not self.whapi_base_url or not self.whapi_token:
            print("WhatsApp API ayarları eksik, interaktif mesaj gönderilemedi.")
            return False

        try:
            to_number = user_id.split('@')[0] if '@' in user_id else user_id
            
            headers = {
                "Authorization": f"Bearer {self.whapi_token}",
                "Content-Type": "application/json",
                "Accept": "application/json"
            }
            
            url = f"{self.whapi_base_url}/messages/interactive"
            # User confirmed schema: Flat payload, no "interactive" wrapper key.
            # { "to": "...", "type": "button", "action": { ... } }
            
            payload = {"to": to_number}
            payload.update(interactive_data)
            
            response = requests.post(url, headers=headers, json=payload)
            
            if response.status_code >= 400:
                print(f"WHAPI Error: {response.status_code} - {response.text}")
                
            response.raise_for_status()
            return True
                
        except Exception as e:
            print(f"İnteraktif mesaj gönderme hatası: {e}")
            # Fallback text message? Maybe not for buttons.
            return False 

    def analyze_image(self, image_url: str) -> Optional[Dict[str, Any]]:
        """Görseli analiz eder"""
        # Şimdilik devre dışı veya Agent'a eklenebilir.
        return None

    def mesaj_siniflandir(self, mesaj: str) -> Any:
        """Mesajı sadece sınıflandırır (Agent kullanarak)"""
        try:
            # Sınıflandırma için agent'ı kullan (geçmişsiz)
            active_departments = self.conversation_manager.get_active_departments()
            decision = self.agent.process_message(mesaj, [], departmanlar=active_departments)
            
            ticket_data = decision.get("ticket_data", {})
            
            # App.py'nin beklediği yapı (dot notation desteği için dataclass benzeri yapı)
            class SiniflandirmaSonucu:
                def __init__(self, dept, kat):
                    self.departman = dept
                    self.kategori = kat
            
            return SiniflandirmaSonucu(
                ticket_data.get("department", "Diğer"),
                ticket_data.get("category", "bilgi")
            )
        except Exception as e:
            print(f"Sınıflandırma hatası: {e}")
            class ErrorResult:
                departman = "Bilinmiyor"
                kategori = "talep"
            return ErrorResult()

    def mesaj_isle(self, mesaj: str, user_id: str) -> str:
        """Gelen mesajı Agent ile işler"""
        print(f"\n=== Agent İşleme Başladı: {user_id} ===")
        print(f"Mesaj: {mesaj}")

        # 1. Mesajı geçmişe ekle (Kanıt olması için en başta kaydediyoruz)
        self.conversation_manager.add_message(user_id, mesaj, "kullanıcı")

        # --- KVKK / Rıza Kontrolü Başlangıcı ---
        # 2. Kullanıcının onayı var mı kontrol et
        try:
            has_consent = self.conversation_manager.get_user_consent(user_id)
            print(f"DEBUG: Has Consent for {user_id}: {has_consent}")
            
            if not has_consent:
                # 0. Sistem ayarlarını çek
                settings = self.conversation_manager.get_settings()
                belediye_adi = settings.get('belediye_adi') or "Belediyemiz"
                asistan_adi = settings.get('ai_ismi') or "Çözüm Merkezi Asistanı"
                website = settings.get('web_sitesi') or "web sitemiz"
                cagri_merkezi = settings.get('cagri_merkezi') or "çağrı merkezimiz"

                # Onay yoksa, gelen mesaj onay mesajı mı diye bak
                clean_msg = mesaj.strip().lower()
                
                if clean_msg in ["onaylıyorum", "onayliyorum", "evet", "kabul ediyorum"]:
                    # Onay verildi
                    self.conversation_manager.set_user_consent(user_id, True)
                    welcome_back = "Sizlere nasıl yardımcı olabilirim?"
                    self.send_text_message(user_id, welcome_back)
                    self.conversation_manager.add_message(user_id, welcome_back, "bot")
                    # Konuşma akışını burada kesiyoruz, kullanıcı yeni isteğini yazmalı
                    return welcome_back
                
                elif clean_msg in ["onaylamıyorum", "onaylamiyorum", "hayır", "hayir", "red"]:
                    # Reddedildi
                    rejection_msg = f"Açık Rıza metnini onaylamadığınız için ne yazık ki konuşmamamızı sonlandırıyorum. Dilerseniz bize {website} adresinden veya {cagri_merkezi} numarasından erişebilirsiniz."
                    self.send_text_message(user_id, rejection_msg)
                    self.conversation_manager.add_message(user_id, rejection_msg, "bot")
                    return rejection_msg
                
                else:
                    # Henüz onay yok ve gelen mesaj onay/red değil (ilk mesaj vs.)
                    # 1. Karşılama mesajı gönder
                    welcome_msg = f"Merhaba ben {asistan_adi}, hoş geldiniz."
                    self.send_text_message(user_id, welcome_msg)
                    self.conversation_manager.add_message(user_id, welcome_msg, "bot")
                    
                    # 2. Rıza metni ve butonları gönder
                    consent_text = (
                        f"Yazışmalarımız sizlere hizmet sunabilmek adına {belediye_adi} tarafından kayıt altına alınmaktadır. "
                        "Veri sorumlusu sıfatıyla işlediğimiz kişisel verilerinize ilişkin olarak; "
                        f"aydınlatma metnimize {website} üzerinden erişebilirsiniz.\n\n"
                        "Yukarıda belirtilen işleme koşullarını kabul ediyorsanız lütfen açık rıza metnini onaylayınız."
                    )
                    
                    buttons_data = {
                        "type": "button",
                        "header": {
                            "text": "Yasal Bilgilendirme"
                        },
                        "body": {
                            "text": consent_text
                        },
                        "action": {
                            "buttons": [
                                {
                                    "type": "quick_reply",
                                    "id": "consent_yes",
                                    "title": "Onaylıyorum"
                                },
                                {
                                    "type": "quick_reply",
                                    "id": "consent_no",
                                    "title": "Onaylamıyorum"
                                }
                            ]
                        }
                    }
                    
                    success = self.send_interactive_message(user_id, buttons_data)
                    self.conversation_manager.add_message(user_id, consent_text + " [Butonlar]", "bot")
                    
                    if not success:
                        # Fallback to text if interactive fails
                        fallback_text = f"{consent_text}\n\n(Lütfen 'Onaylıyorum' veya 'Onaylamıyorum' yazınız)"
                        self.send_text_message(user_id, fallback_text)
                    
                    return "Consent requested"
        except Exception as e:
            print(f"Rıza kontrolü hatası: {e}")
            # Hata durumunda güvenli taraf: devam etme, logla
            return "Sistem hatası"
        # --- KVKK / Rıza Kontrolü Bitişi ---
        
        # 2. Aktif bir konuşma yoksa oluştur (State takibi için)
        if not self.conversation_manager.get_conversation_state(user_id):
            self.conversation_manager.create_conversation(user_id)

        # 3. Geçmişi getir
        history = self.conversation_manager.get_conversation_history(user_id, limit=6)
        
        # 4. Dinamik Departmanları Getir
        active_departments = self.conversation_manager.get_active_departments()
        print(f"Aktif Departmanlar: {active_departments}")

        # 5. Dinamik Ayarları Getir
        system_settings = self.conversation_manager.get_settings()
        if system_settings:
            print(f"Sistem Ayarları DB'den yüklendi: {system_settings.get('belediye_adi')}")

        # 6. Agent Kararı
        decision = self.agent.process_message(
            mesaj, 
            history, 
            departmanlar=active_departments,
            config_override=system_settings
        )
        
        action = decision.get("action", "reply")
        reply_text = decision.get("reply_text", "Anlaşılamadı.")
        ticket_data = decision.get("ticket_data", {})
        
        print(f"Agent Kararı: {action} | Yanıt: {reply_text}")

        # 5. Yanıtı gönder
        self.send_text_message(user_id, reply_text)
        self.conversation_manager.add_message(user_id, reply_text, "bot")
        
        # Her durumda departman ve kategoriyi güncelle (Dashboard'da Bilinmiyor görünmemesi için)
        if ticket_data:
            self.conversation_manager.update_conversation_state(user_id, {
                'son_departman': ticket_data.get("department"),
                'son_kategori': ticket_data.get("category"),
                'son_mesaj_tipi': ticket_data.get("category"), # Dashboard consistency
                'aciklama': ticket_data.get("summary", mesaj)
            })

        # 6. Durum Yönetimi
        if action == "reply":
            # AI yanıtladı ve işlem bitti, 'ai_resolved' olarak işaretle
            self.conversation_manager.complete_conversation(user_id, final_status='ai_resolved')
            
        elif action == "create_ticket":
            # İş emri oluşturma
            self.conversation_manager.update_conversation_state(user_id, {
                'adres': ticket_data.get("location"),
                'adres_bekleniyor': False
            })
            # Konuşmayı 'active' statüsüyle kaydet (Henüz tamamlanmadı, admin işlem yapacak)
            self.conversation_manager.complete_conversation(user_id, final_status='active')
            print(">>> Bilet Oluşturuldu ve Konuşma 'active' olarak kapatıldı.")
            
        elif action == "ask_address":
            # Adres bekleniyor flag'ini aç
             self.conversation_manager.update_conversation_state(user_id, {
                'adres_bekleniyor': True
            })
             
        return reply_text