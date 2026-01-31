import os
import sys
import json
from datetime import datetime

# Set test mode logic to avoid actual API calls during verification script if desired, 
# but actually we want to test the logic flow. 
# set TEST_MODE=1 to log instead of send
os.environ['TEST_MODE'] = '1'

# Add src to path
sys.path.append(os.getcwd())

from src.chatbot.chatbot import BelediyeChatbot

def verify_consent_flow():
    print("=== Başlatılıyor: Rıza Akışı Doğrulaması ===")
    
    bot = BelediyeChatbot()
    user_id = "test_consent_user_v1"
    
    # 0. Temizlik: Kullanıcıyı sil veya consent'i false yap
    print("\n[Adım 0] Kullanıcı rızası sıfırlanıyor...")
    bot.conversation_manager.users.delete_one({"user_id": user_id})
    # Ayrıca günlük konuşmayı da temizle ki temiz başlasın
    bot.conversation_manager.conversations.delete_many({"user_id": user_id})
    
    # 1. İlk Mesaj (Merhaba)
    print("\n[Adım 1] Kullanıcı: 'Merhaba'")
    response = bot.mesaj_isle("Merhaba", user_id)
    print(f"Bot Yanıtı: {response}")
    
    # Beklenen: Bot Rıza istemeli -> "Consent requested" (veya loglarda welcome + interactive)
    if response == "Consent requested":
        print(">>> BAŞARILI: Bot rıza istedi.")
    else:
        print(f">>> HATA: Beklenen 'Consent requested', alınan '{response}'")

    # 2. Rıza Reddi Denemesi
    print("\n[Adım 2] Kullanıcı: 'Onaylamıyorum'")
    response = bot.mesaj_isle("Onaylamıyorum", user_id)
    print(f"Bot Yanıtı: {response}")
    
    if "konuşmamamızı sonlandırıyorum" in response:
        print(">>> BAŞARILI: Bot reddi kabul etti ve sonlandırdı.")
    else:
        print(">>> HATA: Bot reddetme mesajı vermedi.")
        
    # 3. Tekrar Sıfırla ve Onay Ver
    print("\n[Adım 3] Kullanıcı rızası tekrar sıfırlanıyor...")
    bot.conversation_manager.users.delete_one({"user_id": user_id})
    bot.conversation_manager.conversations.delete_many({"user_id": user_id})
    
    print("Kullanıcı: 'Selam'")
    bot.mesaj_isle("Selam", user_id) # İlk tetikleme
    
    print("Kullanıcı: 'Onaylıyorum'")
    response = bot.mesaj_isle("Onaylıyorum", user_id)
    print(f"Bot Yanıtı: {response}")
    
    if "nasıl yardımcı olabilirim" in response:
        print(">>> BAŞARILI: Bot onayı kabul etti.")
    else:
        print(">>> HATA: Bot onay mesajı vermedi.")

    # 4. Normal Akış Denemesi
    print("\n[Adım 4] Kullanıcı: 'Su kesintisi var'")
    # Onaylı kullanıcı olduğu için agent devreye girmeli
    # Not: Agent çağrısı LLM'e gidecek mi? Test ortamında mocklamak gerekebilir.
    # Ancak chatbot.py'de agent process_message çağrılıyor.
    # Eğer API key yoksa hata verebilir. Try catch bloğunda hata basılır.
    try:
        response = bot.mesaj_isle("Su kesintisi var", user_id)
        print(f"Bot Yanıtı (Agent): {response}")
        # Eğer hata almazsak ve "Consent requested" dönmezse başarılıdır
        if response != "Consent requested" and "Sistem hatası" not in response:
             print(">>> BAŞARILI: Bot normal akışa geçti.")
        else:
             print(">>> HATA: Bot normal akışa geçemedi.")
    except Exception as e:
        print(f"Agent hatası (normal olabilir API key yoksa): {e}")

if __name__ == "__main__":
    verify_consent_flow()
