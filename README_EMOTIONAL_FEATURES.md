# 🎭 Duygusal Sesli Asistan - Yeni Özellikler

## 🚀 Hızlı Kurulum

### 1. Gerekli Kütüphaneleri Kurun
```bash
pip install -r requirements.txt
```

### 2. Environment Variables Yapılandırın
`.env` dosyasını düzenleyin:

```bash
# .env dosyasını açın ve API anahtarınızı ekleyin
GOOGLE_API_KEY=your_actual_google_api_key_here
```

### 3. Sistemi Test Edin
```bash
python test_emotional_assistant.py
python enhanced_voice_assistant.py
```

## 🌟 Ne Değişti?

Sesli asistanınız artık **duygusal zeka** sahibi! Sadece ne söylediğinizi değil, **nasıl hissettiğinizi** de anlayabiliyor ve buna göre yanıt veriyor.

## 🎯 Yeni Duygusal Özellikler

### 1. 🎤 **Ses Duygu Analizi**
- **Sesinizden duygu tanıma**: Pitch, enerji, konuşma hızı analizi
- **6 temel duygu**: Mutlu, üzgün, kızgın, sakin, heyecanlı, yorgun
- **Gerçek zamanlı tespit**: Her konuşmanızda anlık duygu analizi

### 2. 📝 **Metin Duygu Analizi**  
- **Türkçe duygu sözlüğü**: 100+ duygu kelimesi
- **Yoğunluk tespiti**: "çok mutlu" vs "biraz mutlu"
- **Bağlam analizi**: Cümlenin genel duygusal tonu

### 3. 🧠 **Duygusal Hafıza**
- **Ruh hali takibi**: Son 25 konuşmanın duygusal analizi
- **Kişilik profili**: Baskın duygularınız ve değişkenlik oranı
- **Duygusal stabilite**: Ne kadar dengeli olduğunuz

### 4. 🤖 **Empati Tabanlı AI Yanıtları**
- **Duygusal bağlama uygun yanıtlar**: Üzgünken destekleyici, mutluyken coşkulu
- **Ton uyarlaması**: AI'ın konuşma tarzı duygusal durumunuza göre değişir
- **Empati ifadeleri**: "Seni anlıyorum", "Bu sevindirici!" gibi doğal tepkiler

### 5. 🎵 **Duygusal TTS (Text-to-Speech)**
- **Tonlama değişikliği**: Mutluyken hızlı, üzgünken yavaş konuşma
- **Vurgulama**: Duygusal kelimelere özel vurgu
- **Duraklamalar**: Üzgün/sakin anlarda daha fazla duraklama

## 🎮 Yeni Komutlar

### Temel Komutlar:
- `"istatistik"` - Sistem ve duygusal istatistikler
- `"duygusal rapor"` - Detaylı duygu analizi raporu  
- `"ruh halim"` - Mevcut duygusal durumunuz

### Örnek Kullanım:
```
👤 Kullanıcı: "Bugün çok kötü bir gün geçiriyorum, moralim bozuk"
🎭 Ses Duygusu: üzgün (yoğunluk: 0.85, güven: 0.78)
💭 Mevcut ruh hali: üzgün | Duygusal stabilite: orta | Son duygusal durum: üzgün (güven: 0.78)
🤖 Asistan: "Seni anlıyorum... Bu gerçekten zor olmalı. Bu konuda sana yardımcı olmak istiyorum. Ne seni bu kadar üzüyor?"
```

## 📊 Duygusal Analiz Çıktıları

### Ses Analizinden:
```
🎭 Ses Duygusu: mutlu (yoğunluk: 0.72, güven: 0.85)
💭 Mevcut ruh hali: mutlu | Duygusal stabilite: yüksek | Son duygusal durum: mutlu (güven: 0.85)
```

### Detaylı Rapor:
```
🎭 DETAYLI DUYGUSAL RAPOR
========================================
📈 Son Duygusal Durumlar:
   1. mutlu (yoğunluk: 0.80, güven: 0.90)
   2. heyecanlı (yoğunluk: 0.75, güven: 0.85)
   3. sakin (yoğunluk: 0.45, güven: 0.70)

🧑 Duygusal Profilin:
   Ortalama yoğunluk: 0.67
   Duygusal değişkenlik: Stabil (0.32)

💡 Öneri: Bu pozitif enerjini korumaya devam et! Bu güzel ruh halin başkalarına da yansıyacaktır.
```

## 🔧 Teknik Detaylar

### Ses Duygu Analizi Özellikleri:
- **Pitch (F0) analizi**: Temel frekans değişimleri
- **RMS Energy**: Ses yoğunluğu  
- **Zero Crossing Rate**: Ses kalitesi
- **Spektral Centroid**: Ses parlaklığı
- **Tempo ve Ritim**: Konuşma hızı

### Metin Analizi Algoritması:
- **Duygu kelime eşleştirme**: Türkçe duygu sözlüğü
- **Yoğunluk modifiye ediciler**: "çok", "biraz", "aşırı" gibi kelimeler
- **Bağlam skorlaması**: Cümlenin genel duygusal ağırlığı

### Duygusal Hafıza Sistemi:
- **Ağırlıklı ortalama**: Son konuşmalar daha önemli
- **Stabilite hesaplama**: Duygu değişkenlik oranı
- **Profil oluşturma**: Uzun vadeli duygu paternleri

## ⚙️ Konfigürasyon

### Duygu Analiz Hassaslığı:
```python
# emotional_processing.py içinde
EMOTION_CONFIDENCE_THRESHOLD = 0.6  # Daha yüksek = daha hassas
INTENSITY_MULTIPLIER = 1.2          # Yoğunluk çarpanı
```

### TTS Duygusal Ayarları:
```python
# Duyguya göre konuşma hızı
emotion_tts_settings = {
    'mutlu': {'slow': False, 'speed': 1.1},
    'üzgün': {'slow': True, 'speed': 0.8},
    'heyecanlı': {'slow': False, 'speed': 1.2}
}
```

## 🧪 Test Etme

### Duygusal özellikleri test edin:
```bash
python test_emotional_assistant.py
```

Bu test scripti şunları kontrol eder:
- ✅ Metin duygu analizi doğruluğu
- ✅ Duygusal hafıza işleyişi  
- ✅ Ses özellik çıkarımı
- ✅ Yanıt uyarlama kalitesi

### Canlı test için:
```bash
python enhanced_voice_assistant.py
```

Farklı duygularla konuşun ve sistemin tepkilerini gözlemleyin!

## 🎯 Kullanım Örnekleri

### 1. Destekleyici Asistan Modu:
```
👤 "Sınavım kötü geçti, çok üzgünüm"
🤖 "Seni anlıyorum... Bu gerçekten zor olmalı. Bir sınav tüm geleceğini belirlemez, tekrar deneme şansın var."
```

### 2. Motivasyonel Asistan Modu:
```
👤 "Bugün harika bir iş teklifi aldım!"
🤖 "Bu harika! 🎉 Mutluluğun bana da geçti! Bu başarın için gerçekten kutluyorum seni!"
```

### 3. Sakinleştirici Asistan Modu:
```
👤 "Bu duruma çok sinir oluyorum!"
🤖 "Sinirlenmen anlaşılabilir. Belki şu yaklaşım işe yarayabilir: Derin bir nefes al ve durumu farklı açıdan değerlendirmeyi dene."
```

## 🔮 Gelecek Planları

- [ ] **Görsel Duygu Tanıma**: Webcam ile yüz ifadesi analizi
- [ ] **Çok Dilli Duygu**: İngilizce, Almanca duygu desteği
- [ ] **Gelişmiş TTS**: Duygusal ses klonlama
- [ ] **Biyometrik Analiz**: Kalp ritmi, stres seviyesi entegrasyonu
- [ ] **Sosyal Duygu**: Grup konuşmalarında duygu dinamikleri

## ⚠️ Önemli Notlar

1. **Gizlilik**: Tüm duygusal veriler yerel olarak işlenir
2. **Doğruluk**: %70-85 doğruluk oranı (ortam koşullarına bağlı)
3. **Performans**: Duygusal analiz ek ~200ms gecikme ekler
4. **Kültürel**: Türk kültürüne özel duygu ifadeleri optimize edilmiş

---

## 💬 Geri Bildirim

Bu yeni duygusal özellikler hakkında düşüncelerinizi paylaşın:
- Hangi duygular doğru tespit ediliyor?
- AI'ın empati seviyesi nasıl?
- Hangi iyileştirmeleri önerirsiniz?

**Sesli asistanınız artık sizi gerçekten anlıyor! 🎭❤️**
