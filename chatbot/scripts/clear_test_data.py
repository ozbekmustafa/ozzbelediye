import os
from pymongo import MongoClient
from dotenv import load_dotenv

load_dotenv()

MONGODB_URI = os.getenv('MONGODB_URI', 'mongodb://localhost:27017')
DB_NAME = os.getenv('DB_NAME', 'belediye_chatbot')

def clear_test_conversations():
    """Test senaryoları için oluşturulan konuşmaları temizler"""
    try:
        client = MongoClient(MONGODB_URI)
        db = client[DB_NAME]
        conversations = db.daily_conversations
        
        # Test ile başlayan veya senaryo içeren user_id'leri sil
        result = conversations.delete_many({
            'user_id': {'$regex': '^(test_|senaryo)'}
        })
        
        print(f"Temizlenen test kayıt sayısı: {result.deleted_count}")
        client.close()
        return True
    except Exception as e:
        print(f"Temizleme hatası: {e}")
        return False

if __name__ == "__main__":
    print("Test verileri temizleniyor...")
    if clear_test_conversations():
        print("[OK] Test verileri basariyla temizlendi.")
    else:
        print("[HATA] Temizleme basarisiz oldu.")

