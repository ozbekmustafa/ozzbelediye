from src.config.keywords import DEPARTMAN_KEYWORDS, MESAJ_TIPI_KEYWORDS
from src.config.templates import YANIT_SABLONLARI
import json
from datetime import datetime

class BelediyeChatbot:
    def __init__(self):
        self.konusma_gecmisi = {}  # Her kullanıcı için ayrı geçmiş
        self.son_departman = {}  # Son belirlenen departman
        self.son_mesaj_tipi = {}  # Son belirlenen mesaj tipi
        self.adres_bekleniyor = {}  # Adres beklenen kullanıcılar
        
    def mesaj_siniflandir(self, mesaj):
        """Gelen mesajı departman ve tipine göre sınıflandırır"""
        mesaj = mesaj.lower()
        
        # Departman sınıflandırması
        departman_skorlari = {}
        for departman, anahtar_kelimeler in DEPARTMAN_KEYWORDS.items():
            skor = 0
            for kelime in anahtar_kelimeler:
                if kelime.lower() in mesaj:
                    # Tam kelime eşleşmesi için daha yüksek skor
                    if f" {kelime.lower()} " in f" {mesaj} ":
                        skor += 2
                    else:
                        skor += 1
            if skor > 0:
                departman_skorlari[departman] = skor
                
        # Mesaj tipi sınıflandırması
        mesaj_tipi_skorlari = {}
        for tip, anahtar_kelimeler in MESAJ_TIPI_KEYWORDS.items():
            skor = 0
            for kelime in anahtar_kelimeler:
                if kelime.lower() in mesaj:
                    # Tam kelime eşleşmesi için daha yüksek skor
                    if f" {kelime.lower()} " in f" {mesaj} ":
                        skor += 2
                    else:
                        skor += 1
            if skor > 0:
                mesaj_tipi_skorlari[tip] = skor
                
        # En yüksek skora sahip departmanı ve mesaj tipini seç
        departman = max(departman_skorlari.items(), key=lambda x: x[1])[0] if departman_skorlari else "Bilinmiyor"
        mesaj_tipi = max(mesaj_tipi_skorlari.items(), key=lambda x: x[1])[0] if mesaj_tipi_skorlari else "bilgi isteme"
        
        return departman, mesaj_tipi
        
    def mesaj_isle(self, mesaj, user_id):
        """Gelen mesajı işler ve uygun yanıtı döndürür"""
        # Kullanıcı geçmişini başlat
        if user_id not in self.konusma_gecmisi:
            self.konusma_gecmisi[user_id] = []
            self.adres_bekleniyor[user_id] = False
            self.son_departman[user_id] = "Bilinmiyor"
            self.son_mesaj_tipi[user_id] = "bilgi isteme"
            
        # Mesajı geçmişe ekle    
        self.gecmis_ekle(user_id, mesaj, "kullanıcı")
        
        print(f"Adres bekleniyor mu: {self.adres_bekleniyor.get(user_id, False)}")  # Debug için
        print(f"Son departman: {self.son_departman.get(user_id)}")  # Debug için
        print(f"Son mesaj tipi: {self.son_mesaj_tipi.get(user_id)}")  # Debug için
        
        # Adres bekleniyor mu kontrol et
        if self.adres_bekleniyor.get(user_id, False):
            # Adresi kaydet ve işlemi tamamla
            self.adres_bekleniyor[user_id] = False
            departman = self.son_departman.get(user_id)
            mesaj_tipi = self.son_mesaj_tipi.get(user_id)
            yanit = f"{departman} departmanına {mesaj_tipi} talebiniz alınmıştır. Belirttiğiniz adres: {mesaj}. En kısa sürede ilgilenilecektir."
            self.gecmis_ekle(user_id, yanit, "sistem")
            return yanit
            
        # Yeni mesajı sınıflandır
        departman, mesaj_tipi = self.mesaj_siniflandir(mesaj)
        
        # Departman ve mesaj tipini kaydet
        if departman != "Bilinmiyor":  # Sadece geçerli bir departman bulunduğunda güncelle
            self.son_departman[user_id] = departman
            self.son_mesaj_tipi[user_id] = mesaj_tipi
        
        print(f"Yeni departman: {departman}, Yeni mesaj tipi: {mesaj_tipi}")  # Debug için
        
        # Yanıt şablonunu seç
        if departman != "Bilinmiyor" and mesaj_tipi in ["şikayet", "talep"]:
            self.adres_bekleniyor[user_id] = True
            print(f"Adres bekleme durumu güncellendi: {self.adres_bekleniyor[user_id]}")  # Debug için
            yanit = "Lütfen işlemin gerçekleştirileceği açık adresi yazınız."
            self.gecmis_ekle(user_id, yanit, "sistem")
            return yanit
            
        if mesaj_tipi in YANIT_SABLONLARI:
            if departman in YANIT_SABLONLARI[mesaj_tipi]:
                yanit = YANIT_SABLONLARI[mesaj_tipi][departman].format(departman=departman)
            else:
                yanit = YANIT_SABLONLARI[mesaj_tipi]["genel"]
            self.gecmis_ekle(user_id, yanit, "sistem")
            return yanit
            
        yanit = "Hangi konuda bilgi veya destek istediğinizi anlayamadım. Lütfen talebinizi daha detaylı açıklar mısınız?"
        self.gecmis_ekle(user_id, yanit, "sistem")
        return yanit

    def gecmis_ekle(self, kullanici_id, mesaj, kimden="kullanıcı"):
        """Konuşma geçmişine mesaj ekler"""
        if kullanici_id not in self.konusma_gecmisi:
            self.konusma_gecmisi[kullanici_id] = []
        
        self.konusma_gecmisi[kullanici_id].append({
            "mesaj": mesaj,
            "kimden": kimden,
            "zaman": datetime.now()
        })

    def adres_bekle(self, kullanici_id):
        """Kullanıcıdan adres beklendiğini işaretler"""
        self.adres_bekleniyor[kullanici_id] = True

    def son_mesajlar(self, kullanici_id, adet=5):
        """Son mesajları getirir"""
        if kullanici_id not in self.konusma_gecmisi:
            return []
        return self.konusma_gecmisi[kullanici_id][-adet:] 