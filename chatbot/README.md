# Belediye Chatbot

Bu proje, belediye hizmetleri için geliştirilmiş bir chatbot uygulamasıdır. Chatbot, vatandaşların mesajlarını analiz ederek uygun departmana yönlendirir ve otomatik yanıtlar oluşturur.

## Özellikler

- Mesaj sınıflandırma (departman ve mesaj tipi belirleme)
- Otomatik yanıt oluşturma
- Mesaj geçmişi kaydetme
- Örnek mesajlar üzerinden arama yapabilme

## Proje Yapısı

```
src/
  ├── chatbot/
  │   └── chatbot.py
  ├── config/
  │   ├── keywords.py
  │   └── templates.py
  ├── data/
  │   ├── ornek_mesajlar.json
  │   └── mesaj_gecmisi.json
  └── tests/
      └── test_chatbot.py
```

## Kurulum

1. Python 3.6 veya üzeri sürümü yükleyin
2. Projeyi klonlayın
3. Gerekli bağımlılıkları yükleyin:
```bash
pip install -r requirements.txt
```

## Kullanım

```python
from src.chatbot.chatbot import BelediyeChatbot

# Chatbot örneği oluştur
chatbot = BelediyeChatbot()

# Mesaj gönder ve yanıt al
yanit = chatbot.mesaj_isle("Sokağımızda çöpler birikmiş")
print(yanit)
```

## Test modu

Yerel senaryo testleri için gerçek WhatsApp API çağrılarını kapatabilirsiniz:

1) Ortam değişkeni ile test modunu açın: `TEST_MODE=1`
2) Çıkan mesajlar `logs/test_messages.log` dosyasına yazılır.
3) Konuşma durumu ve geçmişi için debug endpoint:

```bash
GET /_debug/conversation/<chat_id>
```
Sadece `TEST_MODE=1` iken aktiftir.

## Testler

Testleri çalıştırmak için:

```bash
python -m unittest src/tests/test_chatbot.py -v
```

## Lisans

Bu proje MIT lisansı altında lisanslanmıştır. 