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
                return json.load(f)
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
            # BERT modeli ile sınıflandırma
            inputs = self.tokenizer(mesaj, return_tensors="pt", padding=True, truncation=True, max_length=128)
            
            # Kategori tahmini
            with torch.no_grad():
                kategori_cikti = self.kategori_model(**inputs)
                kategori_logits = kategori_cikti.logits
                kategori_tahmin = torch.argmax(kategori_logits, dim=1).item()
                kategori = self.kategori_labels[str(kategori_tahmin)]
                kategori_guven = torch.nn.functional.softmax(kategori_logits, dim=1)[0][kategori_tahmin].item()
            
            # Departman tahmini
            with torch.no_grad():
                departman_cikti = self.departman_model(**inputs)
                departman_logits = departman_cikti.logits
                departman_tahmin = torch.argmax(departman_logits, dim=1).item()
                departman = self.departman_labels[str(departman_tahmin)]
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
        
    def adres_kontrol(self, mesaj):
        """Mesajın adres içerip içermediğini kontrol eder"""
        adres_kelimeleri = [
            "mahalle", "sokak", "cadde", "apartman", "no", "kat", "daire", "site", 
            "mah", "sk", "cd", "apt", "blok", "kapı no", "numara", "bulvar", 
            "küme evleri", "köy", "belde", "ilçe", "semt", "bölge", "girişi", "çıkışı", "kavşak", "mevki",
            "asfaltı", "caddesi", "sokağı", "mahallesi"
        ]
        
        # Mesajı küçük harfe çevir ve kelimelere ayır
        mesaj_kelimeler = mesaj.lower().split()
        
        # Her kelime için tam eşleşme kontrolü yap
        for kelime in mesaj_kelimeler:
            # Kelimeyi temizle (noktalama işaretlerini kaldır)
            temiz_kelime = ''.join(c for c in kelime if c.isalnum())
            
            # Adres kelimeleriyle tam eşleşme kontrolü
            if temiz_kelime in adres_kelimeleri:
                return True
                
        return False
        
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