import os
import time
import json
import requests

APP_URL = os.environ.get('APP_URL', 'http://127.0.0.1:8080')

def send_text(chat_id: str, text: str):
    payload = {
        "messages": [
            {
                "type": "text",
                "chat_id": f"{chat_id}@whatsapp",
                "text": {"body": text},
                "from_me": False
            }
        ]
    }
    r = requests.post(f"{APP_URL}/webhook", json=payload, timeout=10)
    r.raise_for_status()
    return r.json()

def send_reply(chat_id: str, title: str, id_value: str):
    payload = {
        "messages": [
            {
                "type": "reply",
                "chat_id": f"{chat_id}@whatsapp",
                "reply": {
                    "type": "buttons_reply",
                    "buttons_reply": {
                        "id": f"ButtonsV3:{id_value}",
                        "title": title
                    }
                },
                "from_me": False
            }
        ]
    }
    r = requests.post(f"{APP_URL}/webhook", json=payload, timeout=10)
    r.raise_for_status()
    return r.json()

def send_location(chat_id: str, lat: float, lon: float):
    payload = {
        "messages": [
            {
                "type": "location",
                "chat_id": f"{chat_id}@whatsapp",
                "location": {
                    "latitude": lat,
                    "longitude": lon
                },
                "from_me": False
            }
        ]
    }
    r = requests.post(f"{APP_URL}/webhook", json=payload, timeout=10)
    r.raise_for_status()
    return r.json()

def send_image(chat_id: str, image_id: str = "test_image_id"):
    payload = {
        "messages": [
            {
                "type": "image",
                "chat_id": f"{chat_id}@whatsapp",
                "image": {
                    "id": image_id
                },
                "from_me": False
            }
        ]
    }
    r = requests.post(f"{APP_URL}/webhook", json=payload, timeout=10)
    r.raise_for_status()
    return r.json()

def get_debug_conversation(chat_id: str, scope: str = "all"):
    r = requests.get(f"{APP_URL}/_debug/conversation/{chat_id}", params={"scope": scope}, timeout=10)
    if r.status_code == 200:
        return r.json()
    return {"error": r.text, "status": r.status_code}

def run_scenario(chat_id: str, steps: list, wait: float = 0.2):
    results = []
    for step in steps:
        kind = step.get('type', 'text')
        try:
            if kind == 'text':
                res = send_text(chat_id, step['text'])
            elif kind == 'reply':
                res = send_reply(chat_id, step['title'], step['id'])
            elif kind == 'location':
                res = send_location(chat_id, step['lat'], step['lon'])
            elif kind == 'image':
                res = send_image(chat_id, step.get('image_id', 'test_image_id'))
            else:
                res = {"error": f"unknown step type {kind}"}
        except Exception as e:
            res = {"error": str(e)}
        results.append({"input": step, "result": res})
        time.sleep(wait)
    state_all = get_debug_conversation(chat_id, scope="all")
    state_active = get_debug_conversation(chat_id, scope="active")
    return {"steps": results, "final_state": {"all": state_all, "active": state_active}}

if __name__ == "__main__":
    os.environ['TEST_MODE'] = os.environ.get('TEST_MODE', '1')
    os.makedirs('logs', exist_ok=True)

    scenarios = {
        # === TEMEL AKIŞLAR ===
        # 1. Standart şikayet akışı (karşılama → mesaj → adres)
        "senaryo1": [
            {"type": "text", "text": "Merhaba"},
            {"type": "text", "text": "Mahallemde çöpler toplanmıyor."},
            {"type": "text", "text": "Mevlana Mah. Çiçek Sok. No:12"}
        ],
        # 2. Konum ile şikayet
        "senaryo2": [
            {"type": "text", "text": "Merhaba"},
            {"type": "text", "text": "Yolda çukur var, araçlar zarar görüyor"},
            {"type": "location", "lat": 38.41885, "lon": 27.12872}
        ],
        # 3. Buton menüsü kullanarak tam akış
        "senaryo3": [
            {"type": "text", "text": "Merhaba"},
            {"type": "reply", "title": "Şikayet", "id": "sikayet_button"},
            {"type": "reply", "title": "Temizlik İşleri", "id": "temizlik_isleri_button"},
            {"type": "text", "text": "Çöpler 3 gündür alınmadı"},
            {"type": "text", "text": "Yunus Emre Mah. Atatürk Cd. No:5"}
        ],
        # 4. Fotoğraf ekleyerek şikayet
        "senaryo4": [
            {"type": "text", "text": "Merhaba"},
            {"type": "image", "image_id": "img_123"},
            {"type": "text", "text": "Parkta aydınlatma direği kırık"},
            {"type": "text", "text": "Kartal Mah. Şahin Sk. No:10"}
        ],
        
        # === BİLGİ İSTEME AKIŞLARI ===
        # 5. Basit bilgi sorusu
        "senaryo5": [
            {"type": "text", "text": "Merhaba"},
            {"type": "text", "text": "Park ve bahçeler çalışma saatleri nedir?"}
        ],
        # 6. Farklı departmana bilgi sorusu
        "senaryo6": [
            {"type": "text", "text": "Selam"},
            {"type": "text", "text": "Su kesintisi ne zaman düzelecek?"}
        ],
        
        # === FARKLI BAŞLANGIÇLAR ===
        # 7. Merhaba demeden direkt şikayet
        "senaryo7": [
            {"type": "text", "text": "Çöpler kokuyor, konteyner dolu"},
            {"type": "text", "text": "Gülbahar Mah. Menekşe Sk. No:7"}
        ],
        # 8. Önce adres, sonra açıklama (tersine akış)
        "senaryo8": [
            {"type": "text", "text": "İnönü Mah. 123. Sk. No:45"},
            {"type": "text", "text": "Sokak lambası yanmıyor"},
            {"type": "text", "text": "Çok karanlık, tehlikeli"}
        ],
        # 9. Konum ile başlangıç
        "senaryo9": [
            {"type": "location", "lat": 40.9923, "lon": 28.8607},
            {"type": "text", "text": "Yol çökmüş, acil müdahale gerekli"}
        ],
        # 10. Fotoğraf ile başlangıç
        "senaryo10": [
            {"type": "image", "image_id": "img_only_1"},
            {"type": "text", "text": "Bahçede ağaç devrildi"},
            {"type": "text", "text": "Atatürk Mah. Gazi Cd. No:101"}
        ],
        
        # === SOSYAL MESAJLAR ===
        # 11. Sadece teşekkür ve veda
        "senaryo11": [
            {"type": "text", "text": "Teşekkür ederim"},
            {"type": "text", "text": "Görüşürüz"}
        ],
        # 12. İyi günler dilemeleri
        "senaryo12": [
            {"type": "text", "text": "İyi günler"},
            {"type": "text", "text": "Güle güle"}
        ],
        # 13. Eyvallah tarzı Türkçe teşekkür
        "senaryo13": [
            {"type": "text", "text": "Eyvallah sağol"},
            {"type": "text", "text": "Bay bay"}
        ],
        
        # === ANLAMSIZ/ZOR MESAJLAR ===
        # 14. Anlamsız karakterler, sonra normal mesaj
        "senaryo14": [
            {"type": "text", "text": "ok"},
            {"type": "text", "text": "???"},
            {"type": "text", "text": "Sahilde temizlik yapılmalı"},
            {"type": "text", "text": "Sahil Mah. Kordon Cd. No:9"}
        ],
        # 15. Çok kısa mesajlar
        "senaryo15": [
            {"type": "text", "text": "alo"},
            {"type": "text", "text": "var mısınız"},
            {"type": "text", "text": "Parkta kırık cam var"},
            {"type": "text", "text": "Cumhuriyet Mah. Vatan Cd. No:88"}
        ],
        
        # === FARKLI DEPARTMANLAR ===
        # 16. Zabıta talebi
        "senaryo16": [
            {"type": "text", "text": "Merhaba"},
            {"type": "text", "text": "Kaldırımda seyyar satıcılar var, geçiş zorlaşıyor"},
            {"type": "text", "text": "Kızılırmak Mah. İstiklal Cd. No:22"}
        ],
        # 17. Su ve kanalizasyon şikayeti
        "senaryo17": [
            {"type": "text", "text": "Hi"},
            {"type": "text", "text": "Kanalizasyon kokuyor, taşma riski var"},
            {"type": "text", "text": "Fatih Mah. Hürriyet Sk. No:15"}
        ],
        # 18. Veteriner hizmeti talebi
        "senaryo18": [
            {"type": "text", "text": "Merhabalar"},
            {"type": "text", "text": "Sokak köpekleri için mama bırakılabilir mi?"},
            {"type": "text", "text": "Bahçelievler Mah. Park içi"}
        ],
        # 19. Teknik altyapı talebi
        "senaryo19": [
            {"type": "text", "text": "Selam"},
            {"type": "reply", "title": "Talep", "id": "talep_button"},
            {"type": "reply", "title": "Teknik ve Altyapı Hizmetleri", "id": "teknik_ve_altyapi_hizmetleri_button"},
            {"type": "text", "text": "Yeni asfalt yapılmasını istiyoruz"},
            {"type": "text", "text": "Zafer Mah. 19 Mayıs Bulvarı"}
        ],
        
        # === KARIŞIK GİRİŞLER ===
        # 20. Çoklu fotoğraf + detaylı açıklama
        "senaryo20": [
            {"type": "image", "image_id": "img_a"},
            {"type": "image", "image_id": "img_b"},
            {"type": "text", "text": "Çöp konteyneri kırık, etrafı pislik içinde"},
            {"type": "text", "text": "Barbaros Mah. Liman Sk. No:2"}
        ],
        # 21. Önce konum, sonra fotoğraf, sonra açıklama
        "senaryo21": [
            {"type": "location", "lat": 39.9334, "lon": 32.8597},
            {"type": "image", "image_id": "img_loc_1"},
            {"type": "text", "text": "Park girişindeki çiçekler kurumuş"}
        ],
        # 22. Uzun detaylı şikayet metni
        "senaryo22": [
            {"type": "text", "text": "Merhaba"},
            {"type": "text", "text": "Mahallemizde 2 haftadır çöpler toplanmıyor. Konteynerler taşmış durumda, sokak kokuyor ve sağlık açısından tehlike oluşturuyor. Özellikle çarşamba ve cumartesi günleri çöp arabası hiç gelmiyor."},
            {"type": "text", "text": "Yeşiltepe Mah. Gül Sk. No:34 Daire:5"}
        ],
        
        # === YAZIM HATALARI VE KONUŞMADİLİ ===
        # 23. Yazım hatalarıyla mesaj
        "senaryo23": [
            {"type": "text", "text": "mrb"},
            {"type": "text", "text": "coplerr topplanmıo"},
            {"type": "text", "text": "ataturk mah cicek sok no 7"},
            {"type": "text", "text": "cok kotu durmda"}
        ],
        # 24. Konuşma dili ve kısaltmalar
        "senaryo24": [
            {"type": "text", "text": "slm"},
            {"type": "text", "text": "yol bozuk ya çok kötü"},
            {"type": "text", "text": "Karanfil mah 45 sk no 12"}
        ],
        # 25. Büyük harf kullanımı ve noktalama
        "senaryo25": [
            {"type": "text", "text": "MERHABA"},
            {"type": "text", "text": "PARKTA KIRILAN OYUN ALETLERI VAR!!!"},
            {"type": "text", "text": "FATİH MAH. ÇOCUK PARKI"}
        ],
        
        # === TALEP AKIŞLARI ===
        # 26. Ağaç budama talebi
        "senaryo26": [
            {"type": "text", "text": "Merhaba"},
            {"type": "reply", "title": "Talep", "id": "talep_button"},
            {"type": "reply", "title": "Sosyal, Kültürel ve Spor Hizmetleri", "id": "sosyal_kulturel_ve_spor_hizmetleri_button"},
            {"type": "text", "text": "Parkta ağaçların budanması gerekiyor"},
            {"type": "text", "text": "Merkez Park, Ulus Mah."}
        ],
        # 27. Çoklu sorunlu mesaj, sonra düzelme
        "senaryo27": [
            {"type": "text", "text": "var"},
            {"type": "text", "text": "yok"},
            {"type": "text", "text": "tamam"},
            {"type": "text", "text": "Sokakta çukur çok tehlikeli"},
            {"type": "text", "text": "Sanayi Mah. 4. Sk. No:18"},
            {"type": "text", "text": "Araçlar kırılıyor"}
        ],
        
        # === DETAYLI GERÇEK HAYAT SENARYOLARI ===
        # 28. Yaşlı kişi tarzı mesajlaşma
        "senaryo28": [
            {"type": "text", "text": "Merhabalar evladım"},
            {"type": "text", "text": "Bizim sokakta çöp arabası hiç gelmiyor. Ne olur halledin bu işi. Yaşlıyız biz, çöpleri dışarı taşıyamıyoruz."},
            {"type": "text", "text": "Hacı Bayram Mah. Eski Yol Sk. No:5"}
        ],
        # 29. Acil durum vurgusu
        "senaryo29": [
            {"type": "text", "text": "ACIL!!!"},
            {"type": "text", "text": "Su borusu patladı, cadde su altında kaldı"},
            {"type": "location", "lat": 41.0082, "lon": 28.9784},
            {"type": "text", "text": "Çok acil lütfen"}
        ],
        # 30. Çok kibar ve detaylı mesaj
        "senaryo30": [
            {"type": "text", "text": "Sayın yetkili, iyi günler"},
            {"type": "text", "text": "Mahallemizde bulunan çocuk parkının bakım ve onarıma ihtiyacı var. Salıncaklar kırık, zemin güvenli değil. Çocuklarımızın güvenliği için acil müdahale rica ediyoruz."},
            {"type": "text", "text": "Çamlıca Mah. Merkez Park yanı, 23. Sk."}
        ],
        
        # === EDGE CASE'LER ===
        # 31. Sadece merhaba, sonra veda
        "senaryo31": [
            {"type": "text", "text": "Merhaba"},
            {"type": "text", "text": "Pardon yanlış yazdım"},
            {"type": "text", "text": "Hoşçakal"}
        ],
        # 32. Çok sayıda boşluk ve noktalama
        "senaryo32": [
            {"type": "text", "text": "  merhaba  "},
            {"type": "text", "text": "çöpler...   topplanmıyor!!!"},
            {"type": "text", "text": "  yenimahalle   sk  no  5  "}
        ],
        # 33. Emoji kullanımı
        "senaryo33": [
            {"type": "text", "text": "Merhaba 😊"},
            {"type": "text", "text": "Parkta çok kirli 🤢 temizlik lazım"},
            {"type": "text", "text": "Atatürk mah park 🏞️"}
        ],
        # 34. Uzun adres tanımı
        "senaryo34": [
            {"type": "text", "text": "Merhaba"},
            {"type": "text", "text": "Sokak lambası yanmıyor gece çok karanlık"},
            {"type": "text", "text": "Çankaya Mahallesi Ankara Caddesi No:145 Kat:3 Daire:7 (Migros karşısı, Akbank yanı)"}
        ],
        
        # === ARDIŞIK KONUŞMALAR ===
        # 35. Teşekkür, sonra yeni şikayet
        "senaryo35": [
            {"type": "text", "text": "Merhaba"},
            {"type": "text", "text": "Çöp problemi için teşekkür ederim"},
            {"type": "text", "text": "Teşekkürler"},
            {"type": "text", "text": "Peki"},
            {"type": "text", "text": "Şimdi başka bir sorun var"},
            {"type": "text", "text": "Parkta bank kırık"},
            {"type": "text", "text": "Ulus Mah. Millet Parkı"}
        ],
        
        # === TAKİP MESAJLARI ===
        # 36. Ardışık sorular
        "senaryo36": [
            {"type": "text", "text": "Merhaba"},
            {"type": "text", "text": "Çöpler ne zaman alınacak?"},
            {"type": "text", "text": "Yani hangi gün geliyorsunuz?"},
            {"type": "text", "text": "Tamam anladım, Yıldız Mah. Ay Sk. No:9"},
            {"type": "text", "text": "Çöpler toplanmıyor"}
        ],
        
        # === DEPARTMAN ÇEŞİTLİLİĞİ ===
        # 37. Ulaşım hizmetleri
        "senaryo37": [
            {"type": "text", "text": "Merhaba"},
            {"type": "text", "text": "Otobüs durağı çok kirli, banklar kırık"},
            {"type": "text", "text": "Kızılay Mah. Atatürk Blv. Durak No:15"}
        ],
        # 38. Park ve bahçeler talebi
        "senaryo38": [
            {"type": "text", "text": "Selam"},
            {"type": "text", "text": "Mahalle parkına yeni çiçek dikilmesini istiyoruz"},
            {"type": "text", "text": "Gülistan Mah. Yeni Park alanı"}
        ],
        # 39. İdari destek talebi
        "senaryo39": [
            {"type": "text", "text": "Merhaba"},
            {"type": "text", "text": "Nikah dairesi randevusu nasıl alınır?"},
        ],
        
        # === GERÇEK HAYAT VARYASYONLARI ===
        # 40. Sabah selamlaşması ve detaylı şikayet
        "senaryo40": [
            {"type": "text", "text": "Günaydın"},
            {"type": "text", "text": "Bugün yine çöp arabası gelmedi. Her hafta aynı sorun. Lütfen düzenli toplama yapılsın."},
            {"type": "text", "text": "Beşevler Mah. 7. Sok. No:12"}
        ],
        # 41. Akşam mesajı
        "senaryo41": [
            {"type": "text", "text": "İyi akşamlar"},
            {"type": "text", "text": "Sokakta başıboş köpek var, çocuklar korkuyor"},
            {"type": "text", "text": "Yenişehir Mah. Okul Sk. No:3"},
            {"type": "text", "text": "Lütfen ilgilenin"}
        ],
        # 42. Çift şikayet (aynı konuşmada 2 farklı konu)
        "senaryo42": [
            {"type": "text", "text": "Merhaba"},
            {"type": "text", "text": "Hem çöpler toplanmıyor hem de sokak lambası yanmıyor"},
            {"type": "text", "text": "Emek Mah. Çınar Sk. No:7"}
        ],
        # 43. Foto + konum birlikte
        "senaryo43": [
            {"type": "text", "text": "Merhaba"},
            {"type": "image", "image_id": "foto_cop"},
            {"type": "location", "lat": 39.9208, "lon": 32.8541},
            {"type": "text", "text": "Fotoğrafta görüldüğü gibi çöpler taşmış"}
        ],
        # 44. Şikayet + talep karışık
        "senaryo44": [
            {"type": "text", "text": "Merhaba"},
            {"type": "text", "text": "Çöpler toplanmıyor, bir de yeni konteyner koyun lütfen"},
            {"type": "text", "text": "Orta Mah. 15. Sk. No:11"}
        ],
        # 45. Belirsiz talep, sonra netleşme
        "senaryo45": [
            {"type": "text", "text": "Merhaba"},
            {"type": "text", "text": "Bir şey sormak istiyorum"},
            {"type": "text", "text": "Yani sokağımızda sorun var"},
            {"type": "text", "text": "Çöpler toplanmıyor işte"},
            {"type": "text", "text": "Barış Mah. Ümit Sk. No:20"}
        ]
    }

    all_results = {}
    for name, steps in scenarios.items():
        # chat_id'yi doğrudan senaryo adı yapıyoruz (ör. "senaryo1")
        chat_id = name
        print(f"Running {name}...")
        try:
            result = run_scenario(chat_id, steps)
            all_results[name] = result
        except Exception as e:
            all_results[name] = {"error": str(e)}

    with open('logs/scenario_results.json', 'w', encoding='utf-8') as f:
        json.dump(all_results, f, ensure_ascii=False, indent=2)
    print("Results written to logs/scenario_results.json")


