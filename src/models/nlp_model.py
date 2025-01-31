from transformers import AutoTokenizer, AutoModelForSequenceClassification
import torch
import numpy as np

class TurkceNLP:
    def __init__(self):
        # Etiketleri ve anahtar kelimeleri tanımla
        self.mesaj_tipleri = ["şikayet", "talep", "öneri", "bilgi isteme"]
        self.departmanlar = ["Temizlik İşleri", "Park ve Bahçeler", "Fen İşleri", "Zabıta", "Su ve Kanalizasyon", "Veteriner İşleri", "Diğer"]
        
        # Departman anahtar kelimeleri
        self.departman_keywords = {
            "Temizlik İşleri": ["çöp", "temizlik", "temiz", "süpürme", "atık", "konteyner", "pislik", "koku", "çöpler", "kirli", "sokak temizliği", "toplansın", "toplanmıyor"],
            "Park ve Bahçeler": ["park", "bahçe", "ağaç", "çim", "yeşil alan", "bank", "oyun parkı", "çocuk parkı", "parklar", "ağaçlandırma", "peyzaj", "bank", "oturma", "spor aletleri"],
            "Fen İşleri": ["yol", "kaldırım", "asfalt", "kazı", "altyapı", "üstyapı", "inşaat", "lamba", "ışık", "sokak lambası", "aydınlatma", "çukur", "tamir", "bozuk", "yollar", "sokak lambaları"],
            "Zabıta": ["seyyar", "satıcı", "işgal", "gürültü", "denetim", "ruhsat", "zabıta", "dilenci", "düzen", "seyyar satıcı", "işgaliye", "kaçak"],
            "Su ve Kanalizasyon": ["su", "kanalizasyon", "rögar", "kanal", "tıkanma", "kesinti", "patlak", "taşma", "su kesintisi", "su baskını", "su arıza", "su sızıntı", "atık su"],
            "Veteriner İşleri": ["sokak hayvanı", "sokak hayvanları", "kedi", "köpek", "hayvan", "veteriner", "aşı", "kısırlaştırma", "sahipsiz", "başıboş", "kuduz", "barınak", "besleme", "yaralı hayvan", "toplanma", "toplama", "toplanması", "hayvanların toplanması", "hayvan toplama", "rahatsızlık", "hayvanlar rahatsızlık", "hayvan rahatsızlık"],
            "Diğer": []
        }
        
        # Mesaj tipi anahtar kelimeleri
        self.mesaj_tipi_keywords = {
            "şikayet": ["şikayet", "kötü", "bozuk", "arıza", "sorun", "problem", "rahatsız", "yetersiz", "eksik", "pis", "kirli", "yok", "çalışmıyor", "yapılmıyor", "berbat", "rezalet", "yanmıyor", "kırık", "tehlikeli", "düzensiz", "bakımsız", "saldırgan", "tehdit", "zarar", "rahatsızlık veriyor", "kokuyor", "toplanmıyor", "pis", "toplansın"],
            "talep": ["talep", "istiyorum", "rica", "yapılması", "lazım", "gerek", "ihtiyaç", "lütfen", "yapılsın", "konulsun", "istek", "yapılmalı", "istiyoruz", "olsun", "yapın", "rica ediyorum", "talep ediyorum", "istirham", "gerekiyor", "toplanması", "alınması", "götürülmesi", "toplansın"],
            "öneri": ["öneri", "önerim", "yapılsa", "olsa", "güzel olur", "iyi olur", "yapılabilir", "daha iyi", "şöyle olsa", "keşke", "yapılsa", "olsa", "öneriyorum", "tavsiye", "iyileştirme", "geliştirilmeli"],
            "bilgi isteme": ["bilgi", "nasıl", "ne zaman", "nerede", "kimden", "nedir", "ne durumda", "ne oldu", "ne aşamada", "hangi", "kaç", "kim", "ne kadar", "ne zaman yapılacak", "ne zaman gelecek"]
        }
        
    def mesaj_siniflandir(self, mesaj):
        """Mesajı anahtar kelimelere göre sınıflandırır"""
        mesaj = mesaj.lower()
        print(f"\nMesaj analiz ediliyor: {mesaj}")
        
        # Departman tespiti
        departman_puanlar = {dep: 0 for dep in self.departmanlar}
        for dep, keywords in self.departman_keywords.items():
            for keyword in keywords:
                if keyword.lower() in mesaj:
                    departman_puanlar[dep] += 3  # Temel puan
                    if keyword.lower() in mesaj.split():  # Tam kelime eşleşmesi
                        departman_puanlar[dep] += 2  # Ekstra puan
                        
        print(f"Departman puanları: {departman_puanlar}")
        
        # En yüksek puanlı departmanı seç
        max_puan = max(departman_puanlar.values())
        departman = "Bilinmiyor" if max_puan == 0 else max(departman_puanlar.items(), key=lambda x: x[1])[0]
            
        # Mesaj tipi tespiti
        mesaj_tipi_puanlar = {tip: 0 for tip in self.mesaj_tipleri}
        for tip, keywords in self.mesaj_tipi_keywords.items():
            for keyword in keywords:
                if keyword.lower() in mesaj:
                    mesaj_tipi_puanlar[tip] += 3  # Temel puan
                    if keyword.lower() in mesaj.split():  # Tam kelime eşleşmesi
                        mesaj_tipi_puanlar[tip] += 2  # Ekstra puan
                    
        print(f"Mesaj tipi puanları: {mesaj_tipi_puanlar}")
        
        # En yüksek puanlı mesaj tipini seç
        max_puan = max(mesaj_tipi_puanlar.values())
        mesaj_tipi = "şikayet" if max_puan == 0 else max(mesaj_tipi_puanlar.items(), key=lambda x: x[1])[0]  # Varsayılan olarak şikayet
            
        print(f"Seçilen: Departman={departman}, Mesaj Tipi={mesaj_tipi}")
        return departman, mesaj_tipi
        
    def adres_kontrol(self, mesaj):
        """Mesajın adres içerip içermediğini kontrol eder"""
        adres_kelimeleri = [
            "mahalle", "sokak", "cadde", "apartman", "no", "kat", "daire", "site", 
            "mah", "sk", "cd", "apt", "blok", "kapı no", "numara", "bulvar", 
            "küme evleri", "köy", "belde", "ilçe", "semt", "bölge", "girişi", "çıkışı", "kavşak", "mevki",
            "asfaltı", "caddesi", "sokağı", "mahallesi"
        ]
        return any(kelime in mesaj.lower() for kelime in adres_kelimeleri)
        
    def aciklama_yeterli(self, mesaj):
        """Açıklamanın yeterli detay içerip içermediğini kontrol eder"""
        kelimeler = mesaj.split()
        
        # Minimum kelime ve karakter sayısı kontrolü
        if len(kelimeler) < 2 or len(mesaj) < 10:
            return False
            
        # Özel karakterler ve noktalama işaretleri kontrolü
        noktalama = [".", ",", "!", "?", ";", ":"]
        if not any(char in mesaj for char in noktalama):
            return True  # Noktalama olmasa da kabul et
            
        # Yasaklı kelimeler kontrolü (tek kelimelik anlamsız mesajlar)
        yasakli = ["tamam", "ok", "evet", "hayır", "yok", "var", "olur", "olmaz"]
        if mesaj.lower().strip() in yasakli:
            return False
            
        return True 