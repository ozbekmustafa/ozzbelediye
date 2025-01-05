import unittest
import json
import os
from src.chatbot.chatbot import BelediyeChatbot

class TestBelediyeChatbot(unittest.TestCase):
    def setUp(self):
        self.chatbot = BelediyeChatbot()
        self.test_mesaj = "Sokağımızda çöpler birikmiş, temizlenmesi gerekiyor."
        
    def tearDown(self):
        if os.path.exists("src/data/mesaj_gecmisi.json"):
            os.remove("src/data/mesaj_gecmisi.json")
            
    def test_mesaj_siniflandirma(self):
        departman, mesaj_tipi = self.chatbot.mesaj_siniflandir(self.test_mesaj)
        self.assertEqual(departman, "temizlik işleri")
        self.assertEqual(mesaj_tipi, "talep")
        
    def test_yanit_olusturma(self):
        yanit = self.chatbot.yanit_olustur("temizlik işleri", "talep")
        self.assertIn("ekiplerimiz", yanit)
        self.assertIn("temizlik işleri", yanit.lower())
        
    def test_mesaj_kaydetme(self):
        self.chatbot.mesaj_isle(self.test_mesaj)
        self.assertEqual(len(self.chatbot.mesaj_gecmisi), 1)
        self.assertEqual(self.chatbot.mesaj_gecmisi[0]["kullanici_mesaji"], self.test_mesaj)
        
    def test_ornek_bulma(self):
        ornek_mesaj = {
            "mesaj": "Parkta bank kırılmış",
            "departman": "park ve bahçeler",
            "mesaj_tipi": "şikayet"
        }
        self.chatbot.ornek_mesajlar = [ornek_mesaj]
        
        bulunan = self.chatbot.ornek_bul(departman="park ve bahçeler")
        self.assertEqual(len(bulunan), 1)
        self.assertEqual(bulunan[0], ornek_mesaj["mesaj"])
        
    def test_farkli_mesaj_tipleri(self):
        test_mesajlar = {
            "Çöp konteyneri talep ediyoruz": ("temizlik işleri", "talep"),
            "Otobüs saatleri hakkında bilgi almak istiyorum": ("ulaşım hizmetleri", "bilgi isteme"),
            "Parkın düzenlenmesi için önerim var": ("park ve bahçeler", "öneri"),
            "Hizmetleriniz için teşekkür ederim": ("genel", "teşekkür")
        }
        
        for mesaj, beklenen in test_mesajlar.items():
            departman, mesaj_tipi = self.chatbot.mesaj_siniflandir(mesaj)
            self.assertEqual((departman, mesaj_tipi), beklenen, f"Mesaj: {mesaj}")
            
    def test_siniflandirma_skorlari(self):
        mesaj = "Sokaktaki çöpler ve bozuk yol hakkında şikayetim var"
        departman, mesaj_tipi = self.chatbot.mesaj_siniflandir(mesaj)
        self.assertIn(departman, ["temizlik işleri", "fen işleri"])
        self.assertEqual(mesaj_tipi, "şikayet")
        
    def test_yanit_sablonlari(self):
        mesaj = "Çöp konteyneri talep ediyoruz"
        yanit = self.chatbot.mesaj_isle(mesaj)
        self.assertIn("ekiplerimiz", yanit)
        self.assertIn("temizlik işleri", yanit.lower())
        
    def test_edge_cases(self):
        edge_mesajlar = ["", "???", "123", "test"]
        for mesaj in edge_mesajlar:
            yanit = self.chatbot.mesaj_isle(mesaj)
            self.assertIsInstance(yanit, str)
            self.assertGreater(len(yanit), 0)
            
    def test_mesaj_gecmisi_format(self):
        self.chatbot.mesaj_isle(self.test_mesaj)
        kayit = self.chatbot.mesaj_gecmisi[0]
        
        gerekli_alanlar = ["tarih", "kullanici_mesaji", "departman", "mesaj_tipi", "chatbot_yaniti"]
        for alan in gerekli_alanlar:
            self.assertIn(alan, kayit)
            
    def test_coklu_anahtar_kelime(self):
        mesaj = "Sokaktaki çöpler ve çukurlar için şikayet"
        departman, mesaj_tipi = self.chatbot.mesaj_siniflandir(mesaj)
        self.assertIn(departman, ["temizlik işleri", "fen işleri"])
        self.assertEqual(mesaj_tipi, "şikayet")

if __name__ == "__main__":
    unittest.main() 