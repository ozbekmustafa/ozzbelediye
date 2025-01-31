from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
from src.chatbot.chatbot import BelediyeChatbot
import os
from dotenv import load_dotenv

# .env dosyasını yükle
load_dotenv()

app = Flask(__name__)
CORS(app)
chatbot = BelediyeChatbot()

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
            if message.get('from_me', False):
                print("Kendi gönderdiğimiz mesaj, işlenmeyecek")
                continue
                
            print("\n--- Yeni Mesaj İşleniyor ---")
            message_type = message.get('type')
            chat_id = message.get('chat_id', '').split('@')[0]
            
            if message_type == 'text':
                mesaj = message['text']['body']
                print("\n=== METİN MESAJI ALINDI ===")
                print(f"Mesaj içeriği: {mesaj}")
                mesaj_lower = mesaj.lower().strip()
                
                # Konuşma durumunu kontrol et
                durum = chatbot.conversation_manager.get_conversation_state(chat_id)
                print(f"Mevcut durum: {durum}")
                
                # Eğer açıklama bekleniyorsa
                if durum and durum.get('aciklama_bekleniyor') == True:
                    print("DURUM: Açıklama bekleniyor durumunda mesaj alındı")
                    # Mesajı analiz et
                    departman, mesaj_tipi = chatbot.mesaj_analiz_et(mesaj)
                    print(f"Mesaj analizi - Departman: {departman}, Mesaj Tipi: {mesaj_tipi}")
                    
                    # Mevcut durumu koru ve güncelle
                    yeni_durum = durum.copy()  # Mevcut durumu kopyala
                    yeni_durum.update({
                        'son_departman': departman,
                        'son_mesaj_tipi': mesaj_tipi,
                        'aciklama': mesaj,
                        'aciklama_bekleniyor': False
                    })
                    print(f"Konuşma durumu güncelleniyor: {yeni_durum}")
                    chatbot.conversation_manager.update_conversation_state(chat_id, yeni_durum)
                    
                    # Eğer adres zaten varsa talebi tamamla
                    if durum.get('adres'):
                        yanit = f"{departman} departmanına {mesaj_tipi} talebiniz alınmıştır.\nKonu: {mesaj}\nAdres: {durum.get('adres')}\nEn kısa sürede ilgilenilecektir."
                        print(f"Talep tamamlanıyor. Gönderilecek yanıt: {yanit}")
                        chatbot.send_text_message(chat_id, yanit)
                        chatbot.conversation_manager.complete_conversation(chat_id)
                    else:
                        # Adres iste
                        print("Adres isteniyor...")
                        yeni_durum = durum.copy()  # Mevcut durumu kopyala
                        yeni_durum['adres_bekleniyor'] = True
                        chatbot.conversation_manager.update_conversation_state(chat_id, yeni_durum)
                        yanit = "📍Konu hakkında sizlere destek olabilmemiz adına lütfen adres yazınız veya konumunuzu paylaşınız."
                        chatbot.send_text_message(chat_id, yanit)
                    return jsonify({'status': 'success'})
                
                # Adres kontrolü
                if chatbot.nlp_model.adres_kontrol(mesaj_lower):
                    print("Metin içinde adres tespit edildi")
                    durum = chatbot.conversation_manager.get_conversation_state(chat_id)
                    
                    if durum and durum.get('adres_bekleniyor') == True:
                        print("Adres bekleniyor durumunda adres alındı")
                        yanit = f"{durum.get('son_departman')} departmanına {durum.get('son_mesaj_tipi')} talebiniz alınmıştır.\nKonu: {durum.get('aciklama')}\nAdres: {mesaj}\nEn kısa sürede ilgilenilecektir."
                        chatbot.send_text_message(chat_id, yanit)
                        chatbot.conversation_manager.complete_conversation(chat_id)
                        return jsonify({"status": "success"}), 200
                    else:
                        print("Adres beklenmediği halde adres alındı")
                        # Yeni konuşma başlat
                        chatbot.conversation_manager.create_conversation(chat_id)
                        # Adresi kaydet
                        chatbot.conversation_manager.update_conversation_state(chat_id, {
                            'adres': mesaj,
                            'aciklama_bekleniyor': True
                        })
                        chatbot.send_text_message(chat_id, "Belirttiğiniz adreste yaşadığınız sorunu detaylı bir şekilde açıklayınız.")
                        return jsonify({"status": "success"}), 200
                
                # Önce mesaj analizi yap
                departman, mesaj_tipi = chatbot.mesaj_analiz_et(mesaj)
                print(f"\nAnaliz sonucu - Departman: {departman}, Mesaj Tipi: {mesaj_tipi}")
                
                # Karşılama mesajlarını kontrol et
                karsilama_mesajlari = ["merhaba", "selam", "selamlar", "merhabalar", "hi", "hello", "selamın aleyküm"]
                tesekkur_mesajlari = ["teşekkürler", "teşekkür ederim", "sağolun", "eyvallah", "teşekkür"]
                gule_gule_mesajlari = ["güle güle", "hoşça kal", "görüşürüz", "iyi günler", "iyi akşamlar"]
                
                if mesaj_lower in karsilama_mesajlari:
                    print("Yeni konuşma başlatılıyor...")
                    chatbot.conversation_manager.complete_conversation(chat_id)
                    chatbot.conversation_manager.create_conversation(chat_id)
                    karsilama_metni = "Merhaba👋 X Belediyesi'nin yapay zeka robotuyum. Sizlere yardımcı olacağım. 😊"
                    chatbot.send_text_message(chat_id, karsilama_metni)
                    karsilama_butonlari = chatbot.karsilama_butonlari_olustur(chat_id)
                    chatbot.send_interactive_message(chat_id, karsilama_butonlari)
                    return jsonify({"status": "success"}), 200
                
                elif mesaj_lower in tesekkur_mesajlari:
                    print("Teşekkür mesajı alındı")
                    chatbot.send_text_message(chat_id, "Rica ederim 😊")
                    return jsonify({"status": "success"}), 200
                    
                elif mesaj_lower in gule_gule_mesajlari:
                    print("Güle güle mesajı alındı")
                    chatbot.send_text_message(chat_id, "İyi günler dilerim 👋 Tekrar görüşmek üzere!")
                    chatbot.conversation_manager.complete_conversation(chat_id)
                    return jsonify({"status": "success"}), 200
                
                # Eğer anlamlı bir mesaj ise ve departman/mesaj tipi belirlenebilmişse
                elif departman != 'Bilinmiyor' and mesaj_tipi != 'bilgi isteme':
                    print(f"Departman ve mesaj tipi belirlendi: {departman} - {mesaj_tipi}")
                    # Yeni konuşma başlat
                    chatbot.conversation_manager.create_conversation(chat_id)
                    # Konuşma durumunu güncelle
                    chatbot.conversation_manager.update_conversation_state(chat_id, {
                        'son_departman': departman,
                        'son_mesaj_tipi': mesaj_tipi,
                        'aciklama': mesaj,
                        'adres_bekleniyor': True
                    })
                    yanit = "📍Konu hakkında sizlere destek olabilmemiz adına lütfen adres yazınız veya konumunuzu paylaşınız."
                    chatbot.send_text_message(chat_id, yanit)
                    return jsonify({"status": "success"}), 200
                
                # Mevcut konuşma durumunu kontrol et
                durum = chatbot.conversation_manager.get_conversation_state(chat_id)
                if durum:
                    # Eğer adres bekleniyorsa
                    if durum.get('adres_bekleniyor') == True and ('mahalle' in mesaj_lower or 'mah' in mesaj_lower or 'cadde' in mesaj_lower or 'sokak' in mesaj_lower or 'asfaltı' in mesaj_lower):
                        print("Adres alındı, talep tamamlanıyor")
                        yanit = f"{durum.get('son_departman')} departmanına {durum.get('son_mesaj_tipi')} talebiniz alınmıştır.\nKonu: {durum.get('aciklama')}\nAdres: {mesaj}\nEn kısa sürede ilgilenilecektir."
                        chatbot.send_text_message(chat_id, yanit)
                        chatbot.conversation_manager.complete_conversation(chat_id)
                        return jsonify({"status": "success"}), 200
                    
                    # Açıklama bekleniyorsa
                    elif durum.get('aciklama_bekleniyor') == True:
                        print("Açıklama alındı, adres isteniyor")
                        chatbot.conversation_manager.update_conversation_state(chat_id, {
                            'aciklama': mesaj,
                            'aciklama_bekleniyor': False,
                            'adres_bekleniyor': True
                        })
                        yanit = "📍Konu hakkında sizlere destek olabilmemiz adına lütfen adres yazınız veya konumunuzu paylaşınız."
                        chatbot.send_text_message(chat_id, yanit)
                        return jsonify({"status": "success"}), 200
                
                # Hiçbir koşul sağlanmadıysa
                print("Mesaj anlaşılamadı")
                chatbot.send_text_message(chat_id, "Lütfen talebinizi daha açık bir şekilde belirtir misiniz?")
            
            elif message_type == 'interactive' or message_type == 'reply':
                # Buton yanıtını al
                button_id = None
                button_title = None
                
                if message_type == 'reply':
                    reply_data = message.get('reply', {})
                    if reply_data.get('type') == 'list_reply':
                        button_id = reply_data.get('list_reply', {}).get('id', '')
                        button_title = reply_data.get('list_reply', {}).get('title', '')
                elif message_type == 'interactive':
                    button_reply = message.get('interactive', {}).get('list_reply', {})
                    button_title = button_reply.get('title', '')
                    button_id = button_reply.get('id', '')
                
                print(f"Buton yanıtı alındı - ID: {button_id}, Title: {button_title}")
                
                # Şikayet/Talep/Öneri seçimi ise
                if button_title in ["Şikayet", "Talep", "Öneri"]:
                    print(f"Mesaj tipi seçildi: {button_title}")
                    chatbot.conversation_manager.update_conversation_state(chat_id, {
                        'son_mesaj_tipi': button_title.lower()
                    })
                    departman_butonlari = chatbot.departman_butonlari_olustur(chat_id, button_title)
                    chatbot.send_interactive_message(chat_id, departman_butonlari)
                    return jsonify({"status": "success"}), 200
                
                # Departman seçimi ise
                elif button_title in ["Temizlik İşleri", "Park ve Bahçeler", "Fen İşleri", "Zabıta", "Su ve Kanalizasyon", "Veteriner İşleri", "Diğer"]:
                    print(f"Departman seçildi: {button_title}")
                    durum = chatbot.conversation_manager.get_conversation_state(chat_id)
                    mesaj_tipi = durum.get('son_mesaj_tipi', 'bilgi isteme')
                    
                    chatbot.conversation_manager.update_conversation_state(chat_id, {
                        'son_departman': button_title,
                        'aciklama_bekleniyor': True
                    })
                    
                    yanit = f"{button_title} departmanı ile ilgili {mesaj_tipi}inizi detaylı bir şekilde açıklayınız."
                    chatbot.send_text_message(chat_id, yanit)
                    return jsonify({"status": "success"}), 200

            elif message_type == 'location':
                print("\n=== KONUM MESAJI ALINDI ===")
                location_data = message.get('location', {})
                latitude = location_data.get('latitude')
                longitude = location_data.get('longitude')
                konum_str = f"Enlem: {latitude}, Boylam: {longitude}"
                print(f"Konum bilgisi: {konum_str}")
                
                # Konuşma durumunu kontrol et
                durum = chatbot.conversation_manager.get_conversation_state(chat_id)
                print(f"Mevcut durum: {durum}")
                
                if durum and durum.get('adres_bekleniyor') == True:
                    print("DURUM: Adres bekleniyor durumunda konum alındı")
                    # Konum bilgisini adres olarak kaydet
                    yanit = f"{durum.get('son_departman')} departmanına {durum.get('son_mesaj_tipi')} talebiniz alınmıştır.\nKonu: {durum.get('aciklama', 'Belirtilmemiş')}\nKonum: {konum_str}\nEn kısa sürede ilgilenilecektir."
                    print(f"Gönderilecek yanıt: {yanit}")
                    chatbot.send_text_message(chat_id, yanit)
                    chatbot.conversation_manager.complete_conversation(chat_id)
                    return jsonify({"status": "success"}), 200
                else:
                    print("DURUM: Adres beklenmediği halde konum alındı")
                    # Yeni konuşma başlat ve konumu kaydet
                    if not durum:
                        print("Yeni konuşma başlatılıyor...")
                        chatbot.conversation_manager.create_conversation(chat_id)
                    
                    yeni_durum = {
                        'adres': konum_str,
                        'aciklama_bekleniyor': True
                    }
                    print(f"Konuşma durumu güncelleniyor: {yeni_durum}")
                    chatbot.conversation_manager.update_conversation_state(chat_id, yeni_durum)
                    
                    yanit = "Paylaştığınız konumda yaşadığınız sorunu detaylı bir şekilde açıklayınız."
                    print(f"Gönderilecek yanıt: {yanit}")
                    chatbot.send_text_message(chat_id, yanit)
                    return jsonify({"status": "success"}), 200

        return jsonify({"status": "success"}), 200
        
    except Exception as e:
        print(f"Hata oluştu: {str(e)}")
        import traceback
        print(traceback.format_exc())
        return jsonify({"status": "error", "message": str(e)}), 500

@app.route('/webhook', methods=['GET'])
def verify_webhook():
    # Webhook doğrulama
    mode = request.args.get('hub.mode')
    token = request.args.get('hub.verify_token')
    challenge = request.args.get('hub.challenge')
    
    print(f"Doğrulama isteği: mode={mode}, token={token}, challenge={challenge}")  # Debug için
    
    if mode and token:
        if mode == "subscribe" and token == os.environ.get('WAAPI_TOKEN'):
            if challenge:
                return challenge, 200
            return jsonify({"status": "success"}), 200
    
    return jsonify({"status": "error", "message": "Invalid verification"}), 403

if __name__ == '__main__':
    app.run(debug=True) 