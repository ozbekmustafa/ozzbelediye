import openai
import json
import os
from typing import Dict, Any

class OpenAISiniflandirici:
    """
    OpenAI API kullanarak düşük güven skoruna sahip mesajları sınıflandıran sınıf.
    """
    
    def __init__(self):
        """
        OpenAI sınıflandırıcıyı başlatır.
        """
        # OpenAI API anahtarını çevresel değişkenden al
        self.api_key = os.environ.get("OPENAI_API_KEY")
        if not self.api_key:
            print("UYARI: OPENAI_API_KEY çevresel değişkeni bulunamadı.")
            self.api_key = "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"
        
        self.client = openai.OpenAI(api_key=self.api_key)
        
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
    
    def siniflandir(self, mesaj, kategori_guven=None, departman_guven=None):
        """
        Mesajı OpenAI API kullanarak sınıflandırır.
        Eğer güven skorları düşükse OpenAI'ya sorar.
        
        Args:
            mesaj (str): Sınıflandırılacak mesaj
            kategori_guven (float, optional): Kategori güven skoru
            departman_guven (float, optional): Departman güven skoru
            
        Returns:
            dict: Sınıflandırma sonuçları
        """
        # Eğer güven skorları yüksekse OpenAI'ya sorma
        if (kategori_guven is not None and kategori_guven >= 0.5 and 
            departman_guven is not None and departman_guven >= 0.5):
            return None
        
        try:
            # OpenAI API'sine istek gönder
            response = self.client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "Sen bir belediye mesaj sınıflandırma asistanısın. Verilen mesajı aşağıdaki kategorilerden birine ve departmanlardan birine sınıflandır. Eğer alakasız saçma bir mesaj ise ilişkilendirme ve departman kategoriyi null dön. Sadece JSON formatında yanıt ver."},
                    {"role": "user", "content": f"Bu mesajı sınıflandır: '{mesaj}'\n\nKategoriler: {', '.join(self.kategori_labels['id_to_kategori'].values())}\nDepartmanlar: {', '.join(self.departman_labels['id_to_departman'].values())}\n\nYanıtı şu formatta ver: {{\"kategori\": \"Kategori Adı\", \"departman\": \"Departman Adı\"}}"}
                ],
                temperature=0.3,
                max_tokens=150
            )
            
            # Yanıtı işle
            yanit = response.choices[0].message.content.strip()
            print(f"OpenAI yanıtı: {yanit}")
            
            # JSON formatındaki yanıtı ayrıştır
            try:
                sonuc = json.loads(yanit)
                kategori = sonuc.get("kategori", "")
                departman = sonuc.get("departman", "")
                
                # Kategori ve departman geçerli mi kontrol et
                #if kategori not in self.kategori_labels['id_to_kategori'].values():
                #    kategori = list(self.kategori_labels['id_to_kategori'].values())[0]  # Varsayılan kategori
                
                #if departman not in self.departman_labels['id_to_departman'].values():
                #    departman = list(self.departman_labels['id_to_departman'].values())[0]  # Varsayılan departman
                
                return {
                    "kategori": kategori,
                    "departman": departman,
                    "kategori_guven": 0.8,  # OpenAI için sabit güven skoru
                    "departman_guven": 0.8,  # OpenAI için sabit güven skoru
                    "ai_siniflandirma": True
                }
            except json.JSONDecodeError:
                print(f"JSON ayrıştırma hatası: {yanit}")
                return None
                
        except Exception as e:
            print(f"OpenAI sınıflandırma hatası: {str(e)}")
            return None 