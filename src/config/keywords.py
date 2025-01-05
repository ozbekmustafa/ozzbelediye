# Departman etiketleri ve anahtar kelimeleri
DEPARTMAN_KEYWORDS = {
    "temizlik işleri": [
        "çöp", "temizlik", "temiz", "kirli", "atık", "konteyner", "ilaçlama", "sinek", 
        "haşere", "mazgal", "çöp kutusu", "temizleme", "temizlensin", "temizlenme",
        "süpürme", "süpürülme", "çöp toplama", "hijyen", "dezenfekte"
    ],
    "zabıta": [
        "seyyar", "satıcı", "gürültü", "işgal", "denetim", "ruhsat", "düzen", "kontrol", 
        "denetleme", "yasak", "güvenlik", "devriye", "kamera", "asayiş", "nizam",
        "düzensizlik", "kaçak", "izinsiz", "denetçi", "zabıta"
    ],
    "fen işleri": [
        "yol", "asfalt", "kaldırım", "çukur", "kazı", "altyapı", "yama", "tamir", 
        "onarım", "çizgi", "trafik", "lamba", "aydınlatma", "yürüyüş yolu", 
        "bisiklet yolu", "yağmur suyu", "mazgal", "bordür", "tretuvar", "mıcır",
        "yol çizgisi", "yaya geçidi", "refüj"
    ],
    "park ve bahçeler": [
        "park", "bahçe", "ağaç", "yeşil alan", "çim", "oyun alanı", "oyuncak", "bank", 
        "oturma", "dinlenme", "otopark", "spor alanı", "spor sahası", "budama", 
        "budansın", "çiçek", "peyzaj", "sulama", "bank", "kamelya", "pergola",
        "parkın", "parkta", "parktaki"
    ],
    "sosyal hizmetler": [
        "yardım", "sosyal", "destek", "yaşlı", "engelli", "ihtiyaç", "aktivite", 
        "etkinlik", "kurs", "eğitim", "kütüphane", "spor salonu", "yoksul",
        "muhtaç", "bakım", "rehabilitasyon", "danışmanlık", "sosyal tesis"
    ],
    "ulaşım hizmetleri": [
        "otobüs", "durak", "sefer", "toplu taşıma", "trafik", "ulaşım", "dakika", 
        "geç", "kalabalık", "ring", "hat", "güzergah", "minibüs", "aktarma",
        "bilet", "kart", "şoför", "sefer saati", "rota", "terminal"
    ],
    "su ve kanalizasyon": [
        "su", "kanalizasyon", "kesinti", "arıza", "taşma", "rögar", "altyapı", 
        "su basması", "patlak", "tıkanıklık", "drenaj", "su şebekesi", "içme suyu",
        "atık su", "su sayacı", "su basıncı", "su kalitesi", "su deposu"
    ],
    "imar ve şehircilik": [
        "imar", "inşaat", "bina", "yapı", "proje", "plan", "ruhsat", "kentsel", 
        "dönüşüm", "toplanma", "planlama", "mimari", "kat", "parselleme",
        "ada", "parsel", "yapılaşma", "imar planı", "imar durumu"
    ],
    "kültür ve sanat": [
        "kültür", "sanat", "etkinlik", "kurs", "sergi", "gösteri", "tiyatro", 
        "sinema", "konser", "festival", "kültürel", "müze", "galeri",
        "workshop", "atölye", "sahne", "performans", "bilet"
    ],
    "veterinerlik hizmetleri": [
        "hayvan", "kedi", "köpek", "sokak hayvanı", "veteriner", "aşı", "tedavi", 
        "mama", "barınak", "sahiplendirme", "kısırlaştırma", "kuduz",
        "besleme", "yaralı hayvan", "bakım", "rehabilitasyon"
    ]
}

# Mesaj tipi anahtar kelimeleri - öncelik sırasına göre
MESAJ_TIPI_KEYWORDS = {
    "şikayet": [
        "şikayet", "şikayetim", "şikayetçiyim", "kötü", "yetersiz", "sorun", "problem", 
        "arıza", "bozuk", "yok", "eksik", "kırık", "tehlikeli", "rahatsız", "düzensiz", 
        "kirli", "pis", "karanlık", "güvensiz", "bakımsız", "çalışmıyor", "toplanmadı", 
        "yanmıyor", "dolu", "çok", "dar", "kalabalık", "geç", "yavaş", "pahalı", 
        "yüksek", "düşük", "az", "sıkıntı", "sıkışık", "taşma", "rahatsızlık"
    ],
    "bilgi isteme": [
        "bilgi", "nasıl", "ne zaman", "nerede", "var mı", "mümkün mü", "ne kadar", 
        "hangi", "nedir", "ne durumda", "ne oldu", "ne olacak", "ne zaman", "kim", 
        "neden", "niçin", "öğrenmek", "sormak", "soruyorum", "bilmek", "hakkında",
        "saatleri", "zamanı", "durumu", "bilgi almak", "bilgi istiyorum"
    ],
    "talep": [
        "talep", "istiyorum", "rica", "yapılmasını", "gerekiyor", "lazım", "lütfen", 
        "gerek", "ihtiyaç", "-sın", "edilsin", "yapılsın", "artırılsın", "düzenlensin", 
        "yenilensin", "konulsun", "alınsın", "eklensin", "istiyoruz", "yapılmalı", 
        "olmalı", "gerekli", "başlatılsın", "hızlandırılsın", "çözülsün", "giderilsin", 
        "önlensin", "başvuru", "başvurmak"
    ],
    "öneri": [
        "öneri", "öneriyorum", "yapılabilir", "daha iyi", "geliştirilmeli", "artırılmalı", 
        "düzenlenmeli", "iyileştirilmeli", "olabilir", "edilebilir", "düşünülebilir",
        "değerlendirilebilir", "bakılabilir", "incelenebilir", "önerim", "için önerim",
        "düzenlenmesi için"
    ],
    "teşekkür": [
        "teşekkür", "teşekkürler", "memnun", "güzel", "iyi", "başarılı", "hoş", 
        "harika", "süper", "mükemmel", "tebrik", "sağolun", "elinize sağlık"
    ]
} 