from flask import Flask, render_template, request, jsonify, Response
from flask_cors import CORS
from src.chatbot.chatbot import BelediyeChatbot, MesajTipi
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
        """Metin mesajını işler (Agent'a iletir)"""
        print("\n=== METİN MESAJI ALINDI (AGENT) ===")
        message_text = message.get('text', {}).get('body', '')
        print(f"Mesaj içeriği: {message_text}")
        
        # Agent'a ilet
        self.chatbot.mesaj_isle(message_text, chat_id)
        
    def _buton_mesaji_isle(self, message: Dict[str, Any], chat_id: str) -> None:
        """Buton mesajını işler - Agent yapısında butonlar azalsa da desteklemek gerekebilir"""
        # Buton cevabı da olsa metin gibi işleyebiliriz, çünkü Agent anlar.
        button_title = None
        if message.get('type') == MesajTuru.REPLY.value:
            reply_data = message.get('reply', {})
            if reply_data.get('type') == 'buttons_reply':
                button_title = reply_data.get('buttons_reply', {}).get('title', '')
        
        if button_title:
            print(f"Buton yanıtı (Metin olarak işleniyor): {button_title}")
            self.chatbot.mesaj_isle(button_title, chat_id)


            
    def _konum_mesaji_isle(self, message: Dict[str, Any], chat_id: str) -> None:
        """Konum mesajını işler ve Agent'a bildirir"""
        print("\n=== KONUM MESAJI ALINDI ===")
        location_data = message.get('location', {})
        latitude = location_data.get('latitude')
        longitude = location_data.get('longitude')
        
        # Agent'ın anlayacağı formatta bir sistem mesajı oluştur
        konum_metni = f"[KONUM PAYLAŞILDI] Enlem: {latitude}, Boylam: {longitude}"
        print(f"Konum Agent'a iletiliyor: {konum_metni}")

        # Konuşma durumunu güncelle (lokasyon bilgisini sakla)
        self.chatbot.conversation_manager.update_conversation_state(chat_id, {
            'location': konum_metni,
            'adres': konum_metni # Geriye dönük uyumluluk için
        })
        
        # Agent'a normal bir mesajmış gibi ilet
        self.chatbot.mesaj_isle(konum_metni, chat_id)
        
    def _fotograf_mesaji_isle(self, message: Dict[str, Any], chat_id: str) -> None:
        """Fotoğraf mesajını işler"""
        print("\n=== FOTOĞRAF MESAJI ALINDI ===")
        image_data = message.get('image', {})
        image_id = image_data.get('id')
        image_url = image_data.get('link')
        print(f"Fotoğraf ID: {image_id}")
        
        # Görsel Analizi (AI)
        analiz_sonucu = None
        #if image_url:
        #    print("Görsel AI analizi başlatılıyor...")
            # Not: analyze_image senkron çalışıyor, uzun sürebilir. 
            # İdealde asenkron olmalı ama şimdilik basit tutuyoruz.
            #analiz_sonucu = self.chatbot.analyze_image(image_url)
        
        # Konuşma durumunu kontrol et
        durum = self.chatbot.conversation_manager.get_conversation_state(chat_id)
        
        # Eğer aktif konuşma varsa
        if durum:
            # Fotoğrafları kaydet
            fotograflar = durum.get('fotograflar', [])
            fotograflar.append(image_data)
            
            update_data = {'fotograflar': fotograflar}
            
            # Eğer analiz başarılıysa ve henüz departman belirlenmediyse veya "Bilinmiyor" ise
            if analiz_sonucu and analiz_sonucu.get('is_relevant'):
                mevcut_dept = durum.get('son_departman')
                if not mevcut_dept or mevcut_dept == 'Bilinmiyor' or mevcut_dept == 'İlgili Birim':
                    update_data['son_departman'] = analiz_sonucu.get('departman')
                    update_data['son_kategori'] = analiz_sonucu.get('kategori')
            
            self.chatbot.conversation_manager.update_conversation_state(chat_id, update_data)
            print(f"Fotoğraf kaydedildi. Toplam fotoğraf sayısı: {len(fotograflar)}")
            
            # Adres bekleniyorsa veya açıklama bekleniyorsa
            if durum.get('adres_bekleniyor'):
                yanit = "Fotoğraf eklendi. Lütfen adresi yazmaya devam ediniz."
                if analiz_sonucu:
                    yanit = f"Görselde '{analiz_sonucu.get('description')}' tespit edildi. Fotoğraf eklendi. Lütfen adresi yazınız."
                self.chatbot.conversation_manager.add_message(chat_id, yanit, kimden='bot')
                self.chatbot.send_text_message(chat_id, yanit)
                return
            
            if durum.get('aciklama_bekleniyor'):
                yanit = "Fotoğrafınız alındı. Başka eklemek istediğiniz bir detay var mı?"
                if analiz_sonucu:
                    yanit = f"Görsel analizi: {analiz_sonucu.get('description')}. {analiz_sonucu.get('departman')} birimine iletilecek. Eklemek istediğiniz detay var mı?"
                self.chatbot.conversation_manager.add_message(chat_id, yanit, kimden='bot')
                self.chatbot.send_text_message(chat_id, yanit)
                return
                
            # Eğer diğer durumlarda fotoğraf attıysa (örn: talep tamamlama aşamasında)
            # Eğer adres varsa talebi tamamla
            if durum.get('adres'):
                self._fotograf_ile_talep_tamamla(chat_id, durum)
                return
            # Fallback: Aktif konuşma var ama özel bir bekleme durumu yok (örn: Merhaba dedikten sonra foto attı)
            print("Fallback fotoğraf işleme: Açıklama isteniyor")
            yanit = "Fotoğrafınız alındı. Lütfen talebinizle ilgili açıklama yapınız."
            
            # Durumu güncelle: Açıklama bekle
            self.chatbot.conversation_manager.update_conversation_state(chat_id, {'aciklama_bekleniyor': True})
            
            # Mesaj gönder
            self.chatbot.conversation_manager.add_message(chat_id, yanit, kimden='bot')
            self.chatbot.send_text_message(chat_id, yanit)
            return
            
        # Yeni konuşma başlat
        self.chatbot.conversation_manager.create_conversation(chat_id)
        
        initial_state = {
            'fotograflar': [image_data],
            'aciklama_bekleniyor': True
        }
        
        yanit = "Fotoğrafınız alındı. Lütfen yaşadığınız sorunu detaylı bir şekilde açıklayınız."
        
        # AI Analiz Sonucuna göre başlat
        if analiz_sonucu and analiz_sonucu.get('is_relevant'):
            initial_state['son_departman'] = analiz_sonucu.get('departman')
            initial_state['son_kategori'] = analiz_sonucu.get('kategori')
            # AI açıklamasını başlangıç açıklaması olarak kullanabiliriz ama kullanıcının onayı iyidir
            # initial_state['aciklama'] = analiz_sonucu.get('description') 
            
            dept = analiz_sonucu.get('departman')
            kat = analiz_sonucu.get('kategori')
            desc = analiz_sonucu.get('description')
            
            yanit = f"Merhaba, gönderdiğiniz fotoğrafta '{desc}' tespit ettim.\n\nBu durumu yetkili birimimiz olan {dept} ekiplerine {kat} olarak iletiyorum.\n\nLütfen varsa ek detayları veya açık adresi yazınız."
        
        self.chatbot.conversation_manager.update_conversation_state(chat_id, initial_state)
        self.chatbot.conversation_manager.add_message(chat_id, yanit, kimden='bot')
        self.chatbot.send_text_message(chat_id, yanit)
        
    def _aciklama_bekleniyor_isle(self, message_text: str, chat_id: str, durum: Dict[str, Any]) -> None:
        """Açıklama bekleniyor durumunu işler"""
        print("DURUM: Açıklama bekleniyor durumunda mesaj alındı")
        
        # Herhangi bir metin gelirse kabul et (sınıflandırma başarısız olsa bile)
        # Eğer önceden departman/kategori belirlenmişse kullan, yoksa sınıflandır
        son_departman = durum.get('son_departman')
        son_kategori = durum.get('son_kategori')
        
        # Sınıflandırma dene
        try:
            siniflandirma_sonucu = self.chatbot.mesaj_siniflandir(message_text)
            if siniflandirma_sonucu.departman and siniflandirma_sonucu.departman != "Bilinmiyor":
                son_departman = siniflandirma_sonucu.departman
            if siniflandirma_sonucu.kategori:
                son_kategori = siniflandirma_sonucu.kategori
        except Exception as e:
            print(f"Sınıflandırma hatası (devam ediliyor): {e}")
        
        # Eğer hala belirsizse varsayılan değerler kullan
        if not son_departman or son_departman == "Bilinmiyor":
            son_departman = "İlgili Birim"
        if not son_kategori:
            son_kategori = MesajTipi.TALEP.value
        
        # Konuşma durumunu güncelle
        yeni_durum = {
            'aciklama': message_text,
            'aciklama_bekleniyor': False,
            'son_departman': son_departman,
            'son_kategori': son_kategori,
            'son_mesaj_tipi': son_kategori.lower() if son_kategori else 'talep'
        }
        self.chatbot.conversation_manager.update_conversation_state(chat_id, yeni_durum)
        
        # Eğer adres zaten varsa talebi adres ile tamamla
        if durum.get('adres'):
            self._talep_tamamla(chat_id, yeni_durum, durum.get('adres'))
            return
            
        # Kategoriye göre adres iste veya tamamla
        kategori_lc = str(son_kategori or '').lower()
        if kategori_lc in [MesajTipi.SIKAYET.value, MesajTipi.TALEP.value]:
            print("Adres isteniyor...")
            yeni_durum['adres_bekleniyor'] = True
            self.chatbot.conversation_manager.update_conversation_state(chat_id, yeni_durum)
            yanit = "📍Konu hakkında sizlere destek olabilmemiz adına lütfen adres yazınız veya konumunuzu paylaşınız."
            self.chatbot.conversation_manager.add_message(chat_id, yanit, kimden='bot')
            self.chatbot.send_text_message(chat_id, yanit)
        else:
            try:
                yanit = self.chatbot.yanit_olustur(message_text, son_departman, son_kategori)
            except Exception:
                yanit = "Talebiniz alınmıştır. En kısa sürede size geri dönüş yapılacaktır."
            self.chatbot.conversation_manager.add_message(chat_id, yanit, kimden='bot')
            self.chatbot.send_text_message(chat_id, yanit)
            self.chatbot.conversation_manager.complete_conversation(chat_id)
        
    def _adres_kontrol_isle(self, message_text: str, chat_id: str, durum: Optional[Dict[str, Any]]) -> None:
        """Adres kontrolünü işler"""
        print("Metin içinde adres tespit edildi")
        
        if durum and durum.get('adres_bekleniyor') == True:
            print("Adres bekleniyor durumunda adres alındı")
            # Adres mesajını kaydet
            #self.chatbot.conversation_manager.add_message(chat_id, message_text, kimden='kullanıcı')
            self._talep_tamamla(chat_id, durum, message_text)
            return
        
        # Eğer açıklama bekleniyor ise ve adres tespiti yapıldıysa:
        # Bu durumda mesaj muhtemelen hatalı sınıflandırılmış (açıklama yerine adres algılanmış)
        # Mesajı açıklama olarak kabul et ve akışa devam et
        if durum and durum.get('aciklama_bekleniyor') == True:
            print("Açıklama bekleniyor ama adres tespiti yapıldı - açıklama olarak işleniyor")
            self._aciklama_bekleniyor_isle(message_text, chat_id, durum)
            return
        
        # Eğer aktif konuşma varsa ve aciklama_bekleniyor=False ise:
        # Mesaj açıklama değil, gerçekten adrestir
        if durum and durum.get('status') == 'active' and not durum.get('aciklama_bekleniyor'):
            print("Aktif konuşmada adres verildi, açıklama olarak değerlendiriliyor")
            # Anlamlı mesaj olarak işle
            siniflandirma_sonucu = self.chatbot.mesaj_siniflandir(message_text)
            if siniflandirma_sonucu.departman != None and siniflandirma_sonucu.kategori != None:
                self._anlamli_mesaj_isle(message_text, chat_id, siniflandirma_sonucu, durum)
                return
            
        print("Adres beklenmediği halde adres alındı - yeni konuşma başlatılıyor")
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

        # Kategoriye göre davran
        kategori_lc = str(siniflandirma_sonucu.kategori or '').lower()
        if kategori_lc in [MesajTipi.SIKAYET.value, MesajTipi.TALEP.value]:
            # Şikayet/Talep: adres iste
            self.chatbot.conversation_manager.update_conversation_state(chat_id, {
                'son_departman': siniflandirma_sonucu.departman,
                'son_kategori': siniflandirma_sonucu.kategori,
                'aciklama': message_text,
                'adres_bekleniyor': True
            })
            yanit = "📍Konu hakkında sizlere destek olabilmemiz adına lütfen adres yazınız veya konumunuzu paylaşınız."
            self.chatbot.send_text_message(chat_id, yanit)
        else:
            # Bilgi isteme: doğrudan yanıtla ve konuşmayı sonlandır
            try:
                yanit = self.chatbot.yanit_olustur(message_text, siniflandirma_sonucu.departman, siniflandirma_sonucu.kategori)
            except Exception:
                yanit = "Talebiniz alınmıştır. En kısa sürede size geri dönüş yapılacaktır."
            self.chatbot.send_text_message(chat_id, yanit)
            self.chatbot.conversation_manager.complete_conversation(chat_id)
        
    def _mevcut_durum_kontrol_isle(self, message_text: str, chat_id: str, durum: Dict[str, Any]) -> None:
        """Mevcut durum kontrolünü işler"""
        # Eğer adres bekleniyorsa
        if durum.get('adres_bekleniyor') == True and self.chatbot.nlp_model.adres_kontrol(message_text):
            print("Adres alındı, talep tamamlanıyor")
            self._talep_tamamla(chat_id, durum, message_text)
            return True
            
        # Açıklama bekleniyorsa
        elif durum.get('aciklama_bekleniyor') == True:
            print("Açıklama alındı (mevcut durum kontrolünde)")
            # _aciklama_bekleniyor_isle fonksiyonuna yönlendir
            self._aciklama_bekleniyor_isle(message_text, chat_id, durum)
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
        try:
            departman_butonlari = self.chatbot.departman_butonlari_olustur(chat_id, button_title)
            self.chatbot.send_interactive_message(chat_id, departman_butonlari)
        except Exception as e:
            print(f"Departman butonları gönderme hatası: {e}")
            # Hata durumunda metin ile sor
            yanit = f"{button_title} için hangi departmanımızla ilgili? Lütfen departman adını yazınız."
            self.chatbot.conversation_manager.add_message(chat_id, yanit, kimden='bot')
            self.chatbot.send_text_message(chat_id, yanit)
        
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
        yanit = "Talebiniz alınmıştır."
        if durum.get('fotograflar'):
            yanit += f"\nEklenen Fotoğraf Sayısı: {len(durum.get('fotograflar'))}"
        yanit += "\nEkiplerimiz en kısa sürede ilgilenecek ve tarafınıza geri dönüş yapacaktır."
        yanit += "\nBu konuyla ilgili konuşmayı sonlandırıyorum. Başka bir konuda yazabilirsiniz."
        self.chatbot.send_text_message(chat_id, yanit)
        self.chatbot.conversation_manager.complete_conversation(chat_id)
        
        
    def _fotograf_ile_talep_tamamla(self, chat_id: str, durum: Dict[str, Any]) -> None:
        """Fotoğraf ile talebi tamamlar"""
        yanit = "Talebiniz alınmıştır."
        yanit += f"\nEklenen Fotoğraf Sayısı: {len(durum.get('fotograflar'))}"
        yanit += "\nEkiplerimiz en kısa sürede ilgilenecek ve tarafınıza geri dönüş yapacaktır."
        yanit += "\nBu konuyla ilgili konuşmayı sonlandırıyorum. Başka bir konuda yazabilirsiniz."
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

# Test modu için debug endpoint'leri
@app.route('/_debug/conversation/<chat_id>', methods=['GET'])
def debug_get_conversation(chat_id: str):
    if os.environ.get('TEST_MODE') != '1':
        return jsonify({"error": "Debug only in TEST_MODE"}), 403
    try:
        scope = request.args.get('scope', 'all')
        state = chatbot.conversation_manager.get_conversation_state(chat_id)
        if scope == 'active':
            # Sadece aktif konuşmanın mesajlarını döndür
            history = (state.get('messages') if state else []) or []
        else:
            history = chatbot.conversation_manager.get_conversation_history(chat_id, limit=50) or []

        def _serialize(obj: Any) -> Any:
            try:
                from datetime import datetime as _dt
                if isinstance(obj, _dt):
                    return obj.isoformat()
                if isinstance(obj, dict):
                    return {k: _serialize(v) for k, v in obj.items()}
                if isinstance(obj, list):
                    return [_serialize(v) for v in obj]
                return obj
            except Exception:
                return str(obj)

        safe_state = _serialize(state) if state is not None else None

        safe_history = []
        for m in history or []:
            try:
                if not isinstance(m, dict):
                    continue
                ts = m.get('timestamp') if m is not None else None
                if hasattr(ts, 'isoformat'):
                    ts_val = ts.isoformat()
                else:
                    ts_val = ts
                safe_history.append({
                    "text": (m.get('text') if m is not None else None),
                    "kimden": (m.get('kimden') if m is not None else None),
                    "timestamp": ts_val
                })
            except Exception:
                # Sorunlu kayıtları atla
                continue

        payload = {
            "state": (safe_state if scope != 'active' else _serialize(state)),
            "history": safe_history
        }
        # jsonify bazı BSON tiplerini (ObjectId vb.) serileştiremez; default=str ile güvenli döndür
        import json as _json
        return Response(_json.dumps(payload, ensure_ascii=False, default=str), mimetype='application/json')
    except Exception as e:
        # Fallback: veriyi doğrudan Mongo'dan çekmeyi dene
        try:
            conv = chatbot.conversation_manager
            from datetime import datetime as _dt
            today = _dt.now().replace(hour=0, minute=0, second=0, microsecond=0)
            doc = conv.conversations.find_one({
                'user_id': chat_id,
                'date': today
            })
            if not doc:
                import json as _json
                return Response(_json.dumps({"state": None, "history": []}, ensure_ascii=False, default=str), mimetype='application/json')

            active = doc.get('active_conversation') or {}
            history_msgs = []
            # Son 3 tamamlanan konuşmadan mesajları topla
            for c in (doc.get('conversations') or [])[-3:]:
                for m in (c.get('messages') or []):
                    history_msgs.append(m)
            # Aktif konuşma mesajlarını ekle
            for m in (active.get('messages') or []):
                history_msgs.append(m)

            # Güvenli serileştir
            import json as _json
            def _safe_msg(m):
                try:
                    ts = m.get('timestamp') if isinstance(m, dict) else None
                    if hasattr(ts, 'isoformat'):
                        ts = ts.isoformat()
                    return {
                        'text': (m.get('text') if isinstance(m, dict) else None),
                        'kimden': (m.get('kimden') if isinstance(m, dict) else None),
                        'timestamp': ts
                    }
                except Exception:
                    return {'text': None, 'kimden': None, 'timestamp': None}

            payload = {
                'state': active,
                'history': [_safe_msg(m) for m in history_msgs][-50:]
            }
            return Response(_json.dumps(payload, ensure_ascii=False, default=str), mimetype='application/json')
        except Exception as e2:
            return jsonify({"error": f"{str(e)} | fallback: {str(e2)}"}), 500

if __name__ == '__main__':
    app.run(debug=True, port=8080) 