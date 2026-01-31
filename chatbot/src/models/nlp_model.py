from transformers import AutoTokenizer, AutoModelForSequenceClassification
import torch
import numpy as np
import json
import os
from .openai_siniflandirici import OpenAISiniflandirici
from typing import Dict, Any

class TurkceNLP:
    def __init__(self):
        # Model ve tokenizer yolları
        self.model_name = "dbmdz/bert-base-turkish-cased"
        self.kategori_model_path = "models/kategori"
        self.departman_model_path = "models/departman"
        self.tokenizer_path = "models/tokenizer"
        
        # Etiketleri tanımla
        self.mesaj_tipleri = ["şikayet", "talep", "öneri", "bilgi isteme"]
        self.departmanlar = ["Temizlik İşleri", "Park ve Bahçeler", "Fen İşleri", "Zabıta", "Su ve Kanalizasyon", "Veteriner İşleri", "Diğer"]
        
        # Etiketleri yükle
        self.kategori_labels = self._load_labels('models/kategori_labels.json')
        self.departman_labels = self._load_labels('models/departman_labels.json')
        
        # OpenAI sınıflandırıcıyı başlat
        self.openai_siniflandirici = OpenAISiniflandirici()
        
        # Modelleri yükle
        self._modelleri_yukle()
        
    def _load_labels(self, file_path: str) -> Dict[str, Any]:
        """JSON etiket dosyasını yükler"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                labels = json.load(f)
                if not labels or not isinstance(labels, dict):
                    raise ValueError(f"Geçersiz etiket dosyası formatı: {file_path}")
                return labels
        except Exception as e:
            print(f"Etiket dosyası yüklenirken hata: {e}")
            return {}
            
    def _modelleri_yukle(self):
        """Eğitilmiş modelleri yükler"""
        try:
            # Tokenizer'ı yükle
            self.tokenizer = AutoTokenizer.from_pretrained(self.tokenizer_path)
            
            # Kategori modelini yükle
            self.kategori_model = AutoModelForSequenceClassification.from_pretrained(self.kategori_model_path)
            self.kategori_model.eval()
            
            # Departman modelini yükle
            self.departman_model = AutoModelForSequenceClassification.from_pretrained(self.departman_model_path)
            self.departman_model.eval()
            
            print("Modeller başarıyla yüklendi.")
            
        except Exception as e:
            print(f"Model yüklenirken hata oluştu: {e}")
            raise e
            
    def mesaj_siniflandir(self, mesaj):
        """Mesajı BERT modeli ile sınıflandırır"""
        mesaj = mesaj.lower()
        print(f"\nMesaj analiz ediliyor: {mesaj}")
        
        try:
            # Etiket dosyalarının yüklendiğinden emin ol
            if not self.kategori_labels or not self.departman_labels:
                raise ValueError("Etiket dosyaları yüklenemedi")
            
            # BERT modeli ile sınıflandırma
            inputs = self.tokenizer(mesaj, return_tensors="pt", padding=True, truncation=True, max_length=128)
            
            # Kategori tahmini
            with torch.no_grad():
                kategori_cikti = self.kategori_model(**inputs)
                kategori_logits = kategori_cikti.logits
                kategori_tahmin = torch.argmax(kategori_logits, dim=1).item()
                
                # Model çıktısını etiket dosyasındaki isimlerle eşleştir
                kategori_map = {
                    0: "Bilgi İsteme",
                    1: "Talep",
                    2: "Şikayet"
                }
                
                if kategori_tahmin not in kategori_map:
                    raise ValueError(f"Geçersiz kategori indeksi: {kategori_tahmin}")
                    
                kategori = kategori_map[kategori_tahmin]
                kategori_guven = torch.nn.functional.softmax(kategori_logits, dim=1)[0][kategori_tahmin].item()
            
            # Departman tahmini
            with torch.no_grad():
                departman_cikti = self.departman_model(**inputs)
                departman_logits = departman_cikti.logits
                departman_tahmin = torch.argmax(departman_logits, dim=1).item()
                
                # Model çıktısını etiket dosyasındaki isimlerle eşleştir
                departman_map = {
                    0: "Sosyal, Kültürel ve Spor Hizmetleri",
                    1: "Teknik ve Altyapı Hizmetleri",
                    2: "Temizlik İşleri",
                    3: "Ulaşım Hizmetleri",
                    4: "Veteriner İşleri",
                    5: "Zabıta Müdürlüğü",
                    6: "İdari ve Destek Hizmetleri"
                }
                
                if departman_tahmin not in departman_map:
                    raise ValueError(f"Geçersiz departman indeksi: {departman_tahmin}")
                    
                departman = departman_map[departman_tahmin]
                departman_guven = torch.nn.functional.softmax(departman_logits, dim=1)[0][departman_tahmin].item()
            
            print(f"BERT sınıflandırma sonucu: Departman={departman} (Güven: {departman_guven:.2f}), Kategori={kategori} (Güven: {kategori_guven:.2f})")
            
            # Güven skoru düşükse OpenAI ile sınıflandır
            if departman_guven < 0.5 or kategori_guven < 0.5:
                print("Güven skoru düşük, OpenAI ile sınıflandırma deneniyor...")
                openai_sonuc = self.openai_siniflandirici.siniflandir(mesaj, kategori_guven, departman_guven)
                
                if openai_sonuc:
                    print(f"OpenAI sınıflandırma sonucu: Departman={openai_sonuc['departman']}, Kategori={openai_sonuc['kategori']}")
                    return openai_sonuc['departman'], openai_sonuc['kategori']
            
            return departman, kategori
            
        except Exception as e:
            print(f"BERT sınıflandırma hatası: {e}")
            
            # Hata durumunda OpenAI ile sınıflandırmayı dene
            print("Hata nedeniyle OpenAI ile sınıflandırma deneniyor...")
            openai_sonuc = self.openai_siniflandirici.siniflandir(mesaj)
            
            if openai_sonuc:
                print(f"OpenAI sınıflandırma sonucu: Departman={openai_sonuc['departman']}, Kategori={openai_sonuc['kategori']}")
                return openai_sonuc['departman'], openai_sonuc['kategori']
            
            # OpenAI de başarısız olursa varsayılan değerleri döndür
            print("Sınıflandırma başarısız, varsayılan değerler döndürülüyor...")
            return "Diğer", "bilgi isteme"

    def analyze_image(self, image_url):
        """Görseli analiz eder"""
        return self.openai_siniflandirici.analyze_image(image_url)
        
    def adres_kontrol(self, mesaj):
        """Mesajın adres içerip içermediğini kontrol eder"""
        mesaj_lower = mesaj.lower()
        
        # 1. URL Kontrolü (Google Maps vb)
        if "maps.google" in mesaj_lower or "goo.gl/maps" in mesaj_lower or "maps.app.goo.gl" in mesaj_lower:
            return True
            
        # 2. Koordinat Kontrolü (Örn: 41.0082, 28.9784)
        import re
        koordinat_pattern = r"(\d{1,2}\.\d{4,}),?\s*(\d{1,2}\.\d{4,})"
        if re.search(koordinat_pattern, mesaj):
            return True

        # 3. Klasik Adres Kelimeleri Kontrolü
        adres_kelimeleri = [
            "mahalle", "sokak", "cadde", "apartman", "no", "kat", "daire", "site", 
            "mah", "sk", "cd", "apt", "blok", "kapı no", "numara", "bulvar", 
            "küme evleri", "köy", "belde", "ilçe", "semt", "bölge", "girişi", "çıkışı", "kavşak", "mevki",
            "asfaltı", "caddesi", "sokağı", "mahallesi"
        ]
        
        # Mesaj çok uzunsa (50 kelimeden fazla) muhtemelen açıklama, adres değil
        kelimeler = mesaj.split()
        if len(kelimeler) > 50:
            return False
        
        # Mesajı küçük harfe çevir ve kelimelere ayır
        mesaj_kelimeler = mesaj_lower.split()
        
        # Adres kelimelerinin sayısını kontrol et - en az 2 adres kelimesi olmalı
        adres_kelime_sayisi = 0
        for kelime in mesaj_kelimeler:
            # Kelimeyi temizle (noktalama işaretlerini kaldır)
            temiz_kelime = ''.join(c for c in kelime if c.isalnum())
            
            # Adres kelimeleriyle tam eşleşme kontrolü
            if temiz_kelime in adres_kelimeleri:
                adres_kelime_sayisi += 1
        
        # En az 2 adres kelimesi olmalı (örn: "mahalle" + "sokak" veya "mah" + "no")
        return adres_kelime_sayisi >= 2
        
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