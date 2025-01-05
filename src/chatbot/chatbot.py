from src.config.keywords import DEPARTMAN_KEYWORDS, MESAJ_TIPI_KEYWORDS
from src.config.templates import YANIT_SABLONLARI
import json
import datetime

class BelediyeChatbot:
    def __init__(self):
        self.ornek_mesajlar = self.ornek_mesajlari_yukle()
        self.mesaj_gecmisi = []
        
    def ornek_mesajlari_yukle(self):
        try:
            with open("src/data/ornek_mesajlar.json", "r", encoding="utf-8") as f:
                data = json.load(f)
                return data.get("mesajlar", [])
        except FileNotFoundError:
            return []

    def mesaj_gecmisini_kaydet(self):
        with open("src/data/mesaj_gecmisi.json", "w", encoding="utf-8") as f:
            json.dump(self.mesaj_gecmisi, f, ensure_ascii=False, indent=2)

    def mesaj_siniflandir(self, mesaj):
        # Departman sınıflandırması
        departman_skorlari = {}
        for departman, anahtar_kelimeler in DEPARTMAN_KEYWORDS.items():
            skor = 0
            for kelime in anahtar_kelimeler:
                if kelime.lower() in mesaj.lower():
                    # Tam kelime eşleşmesi için daha yüksek skor
                    if f" {kelime.lower()} " in f" {mesaj.lower()} ":
                        skor += 2
                    else:
                        skor += 1
            if skor > 0:
                departman_skorlari[departman] = skor

        # Mesaj tipi sınıflandırması
        mesaj_tipi_skorlari = {}
        for tip, anahtar_kelimeler in MESAJ_TIPI_KEYWORDS.items():
            skor = 0
            for kelime in anahtar_kelimeler:
                if kelime.lower() in mesaj.lower():
                    # Tam kelime eşleşmesi için daha yüksek skor
                    if f" {kelime.lower()} " in f" {mesaj.lower()} ":
                        skor += 2
                    else:
                        skor += 1
            if skor > 0:
                mesaj_tipi_skorlari[tip] = skor

        # En yüksek skora sahip departmanı seç
        en_yuksek_departman = max(departman_skorlari.items(), key=lambda x: x[1])[0] if departman_skorlari else "genel"

        # Mesaj tipini belirle
        mesaj_tipi = "bilgi isteme"  # varsayılan tip
        max_skor = 0
        
        # Öncelik sırası: şikayet > bilgi isteme > talep > öneri > teşekkür
        for tip in ["şikayet", "bilgi isteme", "talep", "öneri", "teşekkür"]:
            if tip in mesaj_tipi_skorlari:
                skor = mesaj_tipi_skorlari[tip]
                if skor > max_skor:
                    max_skor = skor
                    mesaj_tipi = tip
                elif skor == max_skor:
                    # Eşit skor durumunda öncelik sırasına göre seç
                    if tip == "şikayet":
                        mesaj_tipi = tip
                    elif tip == "bilgi isteme" and mesaj_tipi not in ["şikayet"]:
                        mesaj_tipi = tip

        return en_yuksek_departman, mesaj_tipi

    def yanit_olustur(self, departman, mesaj_tipi):
        if mesaj_tipi in YANIT_SABLONLARI:
            if departman in YANIT_SABLONLARI[mesaj_tipi]:
                return YANIT_SABLONLARI[mesaj_tipi][departman].format(departman=departman)
            return YANIT_SABLONLARI[mesaj_tipi]["genel"].format(departman=departman)
        return YANIT_SABLONLARI["bilgi isteme"]["genel"].format(departman=departman)

    def mesaj_isle(self, mesaj):
        departman, mesaj_tipi = self.mesaj_siniflandir(mesaj)
        yanit = self.yanit_olustur(departman, mesaj_tipi)
        
        mesaj_kaydi = {
            "tarih": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "kullanici_mesaji": mesaj,
            "departman": departman,
            "mesaj_tipi": mesaj_tipi,
            "chatbot_yaniti": yanit
        }
        self.mesaj_gecmisi.append(mesaj_kaydi)
        self.mesaj_gecmisini_kaydet()
        
        return yanit

    def ornek_bul(self, departman=None, mesaj_tipi=None):
        bulunan_ornekler = []
        for ornek in self.ornek_mesajlar:
            if departman and ornek["departman"] != departman:
                continue
            if mesaj_tipi and ornek["mesaj_tipi"] != mesaj_tipi:
                continue
            bulunan_ornekler.append(ornek["mesaj"])
        return bulunan_ornekler 