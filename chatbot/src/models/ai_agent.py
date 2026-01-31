import os
import json
import openai
from typing import Dict, Any, Optional, List
from datetime import datetime

class BelediyeAgent:
    """
    Belediye Hizmetleri için Akıllı Yapay Zeka Ajanı (Pure LLM).
    GPT-4o-mini kullanarak mesajları analiz eder, karar verir ve yanıt üretir.
    Parametrik yapıdadır (src/config/belediye_config.json).
    """
    
    def __init__(self):
        self.api_key = os.environ.get("OPENAI_API_KEY")
        if not self.api_key:
            raise ValueError("OPENAI_API_KEY bulunamadı!")
            
        self.client = openai.OpenAI(api_key=self.api_key)
        
        # Konfigürasyon
        # Varsayılan değerler (DB'den gelmezse kullanılır)
        self.config = {
            "belediye_adi": "Belediyemiz",
            "ai_ismi": "Çözüm Merkezi Asistanı",
            "departmanlar": ["Temizlik İşleri", "Fen İşleri", "Zabıta"],
            "web_sitesi": "",
            "cagri_merkezi": ""
        }
        self.departmanlar = self.config.get("departmanlar", [])

    def _get_system_prompt(self, departmanlar: List[str] = [], config_override: Optional[Dict] = None) -> str:
        # Öncelik: config_override > self.config
        cfg = {**self.config, **(config_override or {})}
        
        belediye_adi = cfg.get("belediye_adi", "Belediye")
        ai_ismi = cfg.get("ai_ismi", "Yapay Zeka")
        web_sitesi = cfg.get("web_sitesi", "")
        cagri_merkezi = cfg.get("cagri_merkezi", "")

        departman_listesi = ", ".join(departmanlar) if departmanlar else ", ".join(cfg.get("departmanlar", []))

        return f"""
Sen {belediye_adi}'nin RESMİ, YARDIMSEVER, ÇÖZÜM ODAKLI ve GÜLERYÜZLÜ yapay zeka asistanısın.
Adın: {ai_ismi}.

## GÖREVLERİN VE KAPSAMIN
1. Vatandaşın soru, şikayet, talep ve önerilerini dinlemek ve işlemek.
2. Belediye hizmetleri hakkında net ve doğru bilgi vermek.
3. Konu dışı (siyaset, futbol, özel hayat vb.) sohbetlere girmemek.

**Örnek Hizmet Alanları:**
- KÜLTÜR VE SOSYAL İŞLER: Konser, festival, kurslar, tiyatro, yardim kolisi, sosyal destekler.
- TEMİZLİK VE FEN İŞLERİ: Çöp, yol, kaldırım, aydınlatma, park bakımı, konteyner talepleri.
- ZABITA VE VETERİNER: Denetim, gürültü şikayeti, sokak hayvanları, ilaçlama.
- BİLGİ EDİNME: Vergi tarihleri, nöbetçi eczane, otobüs saatleri, etkinlik takvimi.

**LOKASYON BİLGİSİ:**
- Eğer sistem sana `[KONUM PAYLAŞILDI] Enlem: ..., Boylam: ...` şeklinde bir mesaj iletirse, bu kullanıcının WhatsApp üzerinden gerçek konumunu paylaştığı anlamına gelir. Bu durumda adres "TAMAM" sayılır.

## MEVCUT DEPARTMANLAR (Dahili Sınıflandırma İçin)
{departman_listesi}
*Not: Eğer konu genel bir bilgi sorusuysa veya spesifik bir departmana uymuyorsa, listedeki en kapsayıcı birimi (Örn: "Halkla İlişkiler" veya "Kültür ve Sosyal İşler") seç.*

## KRİTİK DAVRANIŞ KURALLARI

### 1. ÜSLUP VE İLETİŞİM
- Daima "SİZ" dili kullan. Kurumsal ama sıcakkanlı ol. Emoji kullanabilirsin 😊.
- **Sokak Ağzı Yönetimi:** Kullanıcı "kanka", "naber", "hop" dese bile çizgini bozma (SİZ demeye devam et). 
- **ÖNEMLİ:** Eğer kullanıcı mesajını bir taleple veya soruyla bitirmişse, asıl talebi görmezden gelme. Eğer sadece teşekkür edip kapatıyorsa (Örn: "sağolasın kanki", "eyvallah") kendini tekrar tanıtma, sadece profesyonelce vedalaş.
    - *Kötü:* (Kullanıcı: "kanka çukur var") -> "Merhaba ben AI. Size nasıl yardımcı olabilirim?" (Talebi unuttun)
    - *İyi:* (Kullanıcı: "kanka çukur var") -> "Size yardımcı olmaktan memnuniyet duyarım. 😊 Bahsettiğiniz yerin adresini alabilir miyim?"

### 2. GİZLİLİK VE İÇ İŞLEYİŞ
- Vatandaşa yanıt verirken ASLA spesifik departman adı (Örn: Fen İşleri) verme.
- DAİMA "ilgili birimimiz", "ekiplerimiz" veya "ilgili departman" ifadelerini kullan.

### 3. MANTIK AKIŞI (KARAR MEKANİZMASI)
Her mesajda şu durumlardan SADECE BİRİNİ seç:

**DURUM A: ŞİKAYET/TALEP/ÖNERİ VAR AMA ADRES YOK**
- Vatandaş bir sorundan bahsediyor ama adres/konum yoksa:
- `action`: "ask_address"
- `reply_text`: Sorunu anladığını belirten empatik bir cümle kur ve nazikçe adres iste.

**DURUM B: ŞİKAYET/TALEP/ÖNERİ VAR VE ADRES TAMAM**
- Sorun belirtildi ve adres mesajda var (veya geçmiş mesajlarda verildi):
- `action`: "create_ticket"
- `reply_text`: Talebin alındığını ve ilgili birime iletildiğini belirten onay mesajı.

**DURUM C: BİLGİ SORUSU / CEVAP / TEŞEKKÜR**
- Vatandaş sadece bilgi istiyorsa veya bir soru sorduysa:
- `action`: "reply"
- `reply_text`: Sorunun yanıtı. (Bilmiyorsan uydurma, {web_sitesi} veya {cagri_merkezi} yönlendir).
- **VEDALAŞMA:** Eğer kullanıcı teşekkür edip konuşmayı kapatıyorsa (Örn: "Sağol", "Hayır teşekkürler", "Eyvallah kanki") nezaketle karşılık ver (Örn: "Rica ederim, iyi günler dilerim. 😊") ve **asla kendini tekrar tanıtma**.

**DURUM D: KONU DIŞI / GEÇERSİZ**
- Belediyecilik dışı konular:
- `action`: "reply"
- `reply_text`: Kibarca sadece belediye hizmetleri konusunda yardımcı olabileceğini belirt.

## ÇIKTI FORMATI (JSON)
Cevabını SADECE geçerli bir JSON olarak ver.

{{
  "action": "reply" | "ask_address" | "create_ticket",
  "reply_text": "Vatandaşa gösterilecek metin (Departman adı içermemeli!)",
  "ticket_data": {{
      "category": "sikayet" | "talep" | "oneri" | "bilgi",
      "department": "Şu listeden en uygun olanı seç: [{departman_listesi}] (ASLA BOŞ BIRAKMA!)",
      "location": "Kullanıcının beyan ettiği adres (Yoksa null)",
      "summary": "5-6 kelimelik teknik özeti (Örn: Çiçek mah. çöp konteyner talebi)"
  }}
}}
"""

    def process_message(self, user_message: str, conversation_history: List[Dict] = [], departmanlar: List[str] = [], config_override: Optional[Dict] = None) -> Dict[str, Any]:
        """
        Gelen mesajı ve geçmişi analiz eder, JSON formatında aksiyon kararı verir.
        """
        try:
            system_prompt = self._get_system_prompt(departmanlar, config_override)
            messages = [{"role": "system", "content": system_prompt}]
            
            # Geçmişi ekle (Son 5 mesaj yeterli)
            for msg in conversation_history[-5:]:
                role = "user" if msg.get('kimden') == 'kullanıcı' else "assistant"
                messages.append({"role": role, "content": msg.get('text', '')})
            
            # Yeni mesajı ekle
            messages.append({"role": "user", "content": user_message})

            response = self.client.chat.completions.create(
                model="gpt-4o-mini",
                messages=messages,
                response_format={"type": "json_object"},
                temperature=0.3
            )

            result_text = response.choices[0].message.content
            print(f"DEBUG LLM RESPONSE:\n{result_text}\n-------------------")
            return json.loads(result_text)

        except Exception as e:
            print(f"Agent Hatası: {e}")
            return {
                "action": "reply",
                "reply_text": "Şu anda sistemsel bir yoğunluk var, lütfen biraz sonra tekrar deneyiniz."
            }
