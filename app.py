from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
from src.chatbot.chatbot import BelediyeChatbot

app = Flask(__name__)
CORS(app)
chatbot = BelediyeChatbot()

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

if __name__ == '__main__':
    app.run(debug=True) 