import openai
import json
import os
from typing import Dict, Any, List, Optional

class OpenAISiniflandirici:
    """
    OpenAI API kullanarak düşük güven skoruna sahip mesajları sınıflandıran sınıf.
    JSON Schema ile structured output kullanarak daha güvenilir sonuçlar üretir.
    """
    
    def __init__(self):
        """
        OpenAI sınıflandırıcıyı başlatır.
        """
        # API Key yönetimi (Güvenlik için env'den alıyoruz)
        self.api_key = os.environ.get("OPENAI_API_KEY")
        if not self.api_key:
            raise ValueError("OPENAI_API_KEY çevresel değişkeni bulunamadı. Lütfen API anahtarınızı ayarlayın.")
        
        self.client = openai.OpenAI(api_key=self.api_key)
        
        # Etiketleri yükle
        self.kategori_labels = self._load_labels('models/kategori_labels.json')
        self.departman_labels = self._load_labels('models/departman_labels.json')

        # Dinamik listeleri hazırla (Validasyon için)
        self.gecerli_kategoriler = list(self.kategori_labels.get('id_to_kategori', {}).values())
        self.gecerli_departmanlar = list(self.departman_labels.get('id_to_departman', {}).values())
        
        if not self.gecerli_kategoriler or not self.gecerli_departmanlar:
            raise ValueError("Etiket dosyaları yüklenemedi veya boş. Lütfen kategori_labels.json ve departman_labels.json dosyalarını kontrol edin.")

    def _load_labels(self, file_path: str) -> Dict[str, Any]:
        """
        JSON etiket dosyasını yükler.
        
        Args:
            file_path (str): Etiket dosyasının yolu
            
        Returns:
            Dict[str, Any]: Yüklenen etiketler
        """
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except FileNotFoundError:
            print(f"UYARI: Etiket dosyası bulunamadı: {file_path}")
            return {}
        except json.JSONDecodeError as e:
            print(f"UYARI: Etiket dosyası JSON formatında değil: {file_path} - {e}")
            return {}
        except Exception as e:
            print(f"UYARI: Etiket dosyası yüklenirken hata: {file_path} - {e}")
            return {}

    def siniflandir(self, mesaj: str, kategori_guven: Optional[float] = None, departman_guven: Optional[float] = None) -> Optional[Dict[str, Any]]:
        """
        Mesajı OpenAI API kullanarak sınıflandırır.
        Eğer güven skorları düşükse OpenAI'ya sorar.
        JSON Schema ile structured output kullanarak sadece geçerli değerleri döndürür.
        
        Args:
            mesaj (str): Sınıflandırılacak mesaj
            kategori_guven (float, optional): Kategori güven skoru
            departman_guven (float, optional): Departman güven skoru
            
        Returns:
            dict: Sınıflandırma sonuçları veya None
        """
        # Eğer güven skorları yüksekse OpenAI'ya sorma
        if (kategori_guven is not None and kategori_guven >= 0.5 and 
            departman_guven is not None and departman_guven >= 0.5):
            return None
        
        try:
            # JSON Schema ile structured output oluştur
            # Bu, modelin sadece belirtilen değerleri kullanmasını garanti eder
            classification_schema = {
                "type": "json_schema",
                "json_schema": {
                    "name": "belediye_siniflandirma",
                    "strict": True,  # Modele kurallara %100 uymasını söyler
                    "schema": {
                        "type": "object",
                        "properties": {
                            "kategori": {
                                "type": ["string", "null"],
                                "enum": self.gecerli_kategoriler + [None],  # Sadece bu listeden seçebilir
                                "description": "Mesajın ait olduğu ana kategori. Eğer mesaj alakasızsa null döndür."
                            },
                            "departman": {
                                "type": ["string", "null"],
                                "enum": self.gecerli_departmanlar + [None],  # Sadece bu listeden seçebilir
                                "description": "İlgili belediye birimi. Eğer mesaj alakasızsa null döndür."
                            }
                        },
                        "required": ["kategori", "departman"],
                        "additionalProperties": False
                    }
                }
            }

            # OpenAI API'sine istek gönder
            response = self.client.chat.completions.create(
                model="gpt-4o-mini",  # Structured output destekler ve daha ucuz
                messages=[
                    {
                        "role": "system", 
                        "content": "Sen belediye mesajlarını sınıflandıran bir asistansın. Verilen listeler dışına ASLA çıkma. Eğer mesaj alakasız veya belediye hizmetleriyle ilgili değilse kategori ve departman için null döndür."
                    },
                    {
                        "role": "user", 
                        "content": f"Mesaj: '{mesaj}'"
                    }
                ],
                response_format=classification_schema,  # Şemayı buraya veriyoruz
                temperature=0.0  # Yaratıcılığı sıfırla, tutarlı sonuçlar için
            )
            
            # Yanıtı işle
            yanit = response.choices[0].message.content
            sonuc = json.loads(yanit)
            
            # ÇİFTE KONTROL (Python tarafında son güvenlik önlemi)
            # OpenAI strict mode kullansa bile, kod tarafında da garantiye alalım
            kategori = sonuc.get("kategori")
            departman = sonuc.get("departman")

            # Eğer kategori geçerli listede değilse null yap
            if kategori is not None and kategori not in self.gecerli_kategoriler:
                print(f"UYARI: Geçersiz kategori döndü: {kategori}, null yapılıyor.")
                kategori = None
            
            # Eğer departman geçerli listede değilse null yap
            if departman is not None and departman not in self.gecerli_departmanlar:
                print(f"UYARI: Geçersiz departman döndü: {departman}, null yapılıyor.")
                departman = None

            print(f"OpenAI sınıflandırma sonucu: Kategori={kategori}, Departman={departman}")

            return {
                "kategori": kategori,
                "departman": departman,
                "kategori_guven": 0.99 if kategori else 0.0,
                "departman_guven": 0.99 if departman else 0.0,
                "ai_siniflandirma": True
            }
                
        except json.JSONDecodeError as e:
            print(f"JSON ayrıştırma hatası: {e}")
            return None
        except Exception as e:
            print(f"OpenAI sınıflandırma hatası: {str(e)}")
            return None 

    def analyze_image(self, image_url: str) -> Optional[Dict[str, Any]]:
        """
        Görseli analiz eder ve ilgili departman/kategori bilgisini döndürür.
        """
        try:
            print(f"Görsel analiz ediliyor: {image_url}")
            
            # JSON Schema ile structured output
            analysis_schema = {
                "type": "json_schema",
                "json_schema": {
                    "name": "image_analysis",
                    "strict": True,
                    "schema": {
                        "type": "object",
                        "properties": {
                            "description": {
                                "type": "string",
                                "description": "Görselin kısa, net bir açıklaması (Türkçe). Görülen sorun veya durum nedir?"
                            },
                            "kategori": {
                                "type": ["string", "null"],
                                "enum": self.gecerli_kategoriler + [None],
                                "description": "Görselin içeriğine uygun kategori."
                            },
                            "departman": {
                                "type": ["string", "null"],
                                "enum": self.gecerli_departmanlar + [None],
                                "description": "Görseldeki sorunu çözecek departman."
                            },
                            "is_relevant": {
                                "type": "boolean",
                                "description": "Görsel bir belediye şikayeti/talebi ile ilgili mi?"
                            }
                        },
                        "required": ["description", "kategori", "departman", "is_relevant"],
                        "additionalProperties": False
                    }
                }
            }

            response = self.client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {
                        "role": "system",
                        "content": "Sen belediye asistanısın. Gönderilen fotoğrafı analiz et, hangi birimi ilgilendirdiğini tespit et."
                    },
                    {
                        "role": "user",
                        "content": [
                            {"type": "text", "text": "Bu fotoğrafta ne var? Belediye birimlerinden hangisini ilgilendirir?"},
                            {
                                "type": "image_url",
                                "image_url": {
                                    "url": image_url
                                }
                            }
                        ]
                    }
                ],
                response_format=analysis_schema,
                max_tokens=300
            )

            yanit = response.choices[0].message.content
            sonuc = json.loads(yanit)
            print(f"Görsel analiz sonucu: {sonuc}")
            return sonuc

        except Exception as e:
            print(f"Görsel analiz hatası: {e}")
            return None 