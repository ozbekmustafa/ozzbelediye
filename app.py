from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
from src.chatbot.chatbot import BelediyeChatbot
import requests
import os
from dotenv import load_dotenv

# .env dosyasını yükle
load_dotenv()

app = Flask(__name__)
CORS(app)
chatbot = BelediyeChatbot()

WAAPI_TOKEN = os.environ.get('WAAPI_TOKEN')
WAAPI_INSTANCE_URL = os.environ.get('WAAPI_INSTANCE_URL', 'https://waapi.app/api/v1')
INSTANCE_ID = os.environ.get('WAAPI_INSTANCE_ID')

def send_waapi_message(to_number, message):
    """
    WaAPI üzerinden mesaj gönderme
    """
    headers = {
        "Authorization": f"Bearer {WAAPI_TOKEN}",
        "Content-Type": "application/json"
    }
    
    # Mesaj gönderme endpoint'i
    url = f"https://waapi.app/api/v1/instances/{INSTANCE_ID}/client/action/send-message"
    print(f"Mesaj gönderme URL: {url}")  # Debug için
    
    payload = {
        "chatId": f"{to_number}@c.us",  # WhatsApp ID formatı
        "message": message  # Mesaj içeriği
    }
    print(f"Mesaj gönderme payload: {payload}")  # Debug için
    
    try:
        # SSL doğrulamasını devre dışı bırak
        response = requests.post(url, headers=headers, json=payload, verify=False)
        print(f"Mesaj gönderme status code: {response.status_code}")  # Debug için
        print(f"Mesaj gönderme yanıtı: {response.text}")  # Debug için
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f"Mesaj gönderme hatası: {e}")
        return None

def send_typing_indicator(to_number):
    """
    Yazıyor... göstergesi gönderme
    """
    headers = {
        "Authorization": f"Bearer {WAAPI_TOKEN}",
        "Content-Type": "application/json"
    }
    
    url = f"https://waapi.app/api/v1/instances/{INSTANCE_ID}/client/action/send-presence"
    
    payload = {
        "chatId": f"{to_number}@c.us",
        "presence": "composing"  # yazıyor durumu
    }
    
    try:
        requests.post(url, headers=headers, json=payload, verify=False)
    except:
        pass

def mark_message_as_read(message_id):
    """
    Mesajı okundu olarak işaretle
    """
    headers = {
        "Authorization": f"Bearer {WAAPI_TOKEN}",
        "Content-Type": "application/json"
    }
    
    url = f"https://waapi.app/api/v1/instances/{INSTANCE_ID}/client/action/mark-as-read"
    
    payload = {
        "messageId": message_id
    }
    
    try:
        requests.post(url, headers=headers, json=payload, verify=False)
    except:
        pass

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/chat', methods=['POST'])
def chat():
    try:
        data = request.get_json()
        message = data.get('message', '')
        
        if not message:
            return jsonify({
                'error': 'Mesaj boş olamaz',
                'success': False
            }), 400
            
        yanit = chatbot.mesaj_isle(message)
        departman, mesaj_tipi = chatbot.mesaj_siniflandir(message)
        
        return jsonify({
            'success': True,
            'response': yanit,
            'departman': departman,
            'mesaj_tipi': mesaj_tipi
        })
    except Exception as e:
        print(f"Hata: {e}")
        return jsonify({
            'error': 'Bir hata oluştu. Lütfen tekrar deneyin.',
            'success': False
        }), 500

@app.route('/api/ornekler')
def ornekleri_getir():
    try:
        departman = request.args.get('departman')
        mesaj_tipi = request.args.get('mesaj_tipi')
        
        ornekler = chatbot.ornek_bul(departman=departman, mesaj_tipi=mesaj_tipi)
        return jsonify({
            'success': True,
            'ornekler': ornekler
        })
    except Exception as e:
        print(f"Hata: {e}")
        return jsonify({
            'error': 'Örnekler yüklenirken bir hata oluştu.',
            'success': False
        }), 500

@app.route('/webhook', methods=['POST'])
def webhook():
    try:
        data = request.get_json()
        print("Gelen webhook verisi:", data)
        
        event_name = data.get('event')
        instance_id = data.get('instanceId')
        event_data = data.get('data', {})
        
        print(f"Event: {event_name}, Instance: {instance_id}")
        
        if event_name == 'message':
            message = event_data.get('message', {})
            
            # Sadece metin mesajlarını işle
            if message.get('type') == 'chat':
                incoming_message = message.get('body', '')
                sender_id = message.get('from', '').replace('@c.us', '')
                
                print(f"Gelen mesaj: {incoming_message} - Gönderen: {sender_id}")
                
                # Yazıyor... göstergesi gönder
                send_typing_indicator(sender_id)
                
                # Chatbot ile yanıt oluştur - kullanıcı ID'sini de gönder
                yanit = chatbot.mesaj_isle(incoming_message, sender_id)
                
                # Yanıtı gönder
                send_waapi_message(sender_id, yanit)
                
                # Mesaj okundu olarak işaretle
                mark_message_as_read(message.get('id'))
        
        return jsonify({"status": "success"}), 200
        
    except Exception as e:
        print(f"Webhook Hatası: {e}")
        return jsonify({"status": "error", "message": str(e)}), 500

@app.route('/webhook', methods=['GET'])
def verify_webhook():
    # Webhook doğrulama
    mode = request.args.get('hub.mode')
    token = request.args.get('hub.verify_token')
    challenge = request.args.get('hub.challenge')
    
    print(f"Doğrulama isteği: mode={mode}, token={token}, challenge={challenge}")  # Debug için
    
    if mode and token:
        if mode == "subscribe" and token == WAAPI_TOKEN:
            if challenge:
                return challenge, 200
            return jsonify({"status": "success"}), 200
    
    return jsonify({"status": "error", "message": "Invalid verification"}), 403

if __name__ == '__main__':
    app.run(debug=True) 