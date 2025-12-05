e# 🎤 Kalabalık Ortamlarda Çalışan Sesli Asistan - Kullanım Kılavuzu

## 🚀 Hızlı Başlangıç

### 1. Gerekli Kütüphaneleri Kurun
```bash
pip install speech_recognition pygame google-generativeai numpy scipy librosa pyaudio
```

### 2. Sistem Testini Çalıştırın
```bash
python quick_test.py
```
✅ "Sistem çalışıyor!" mesajını görmelisiniz.

### 3. Ana Uygulamayı Başlatın
```bash
python enhanced_voice_assistant.py
```

## 🎯 Kalibrasyon Süreci

### İlk Kullanım
1. Program başladığında kalibrasyon teklif edilir
2. **"e"** diyerek kabul edin
3. 3 kez ses örneği verin:
   - "Merhaba, ben [isminiz]. Bu benim sesim."
   - Sessiz ortamda konuşun
   - Net ve açık konuşun

### Kalibrasyon İpuçları
- 🔇 **Sessiz ortam**: Arka plan gürültüsü minimum
- 🎤 **Kaliteli mikrofon**: USB mikrofon önerilir
- 🗣️ **Net konuşma**: Doğal hızda, açık telaffuz
- ⏱️ **Sabır**: Her örnekte 3 saniye konuşun

## 📊 Performans Beklentileri

| Ortam Türü | Başarı Oranı | Öneriler |
|-------------|--------------|----------|
| Sessiz Oda | %90-95 | İdeal ortam |
| Ofis Ortamı | %75-85 | Klavye/klima gürültüsü tolere edilir |
| Kafe/Restoran | %60-75 | Yönlü mikrofon önerilir |
| Kalabalık Alan | %50-65 | Yakın mesafede konuşun |

## 🛠️ Ayarlar ve Optimizasyon

### Hassaslık Ayarları
`enhanced_voice_assistant.py` dosyasında:

```python
# Daha hassas tanıma için
SPEAKER_SIMILARITY_THRESHOLD = 0.8  # Yükselt

# Daha esnek tanıma için  
SPEAKER_SIMILARITY_THRESHOLD = 0.6  # Düşür
```

### Gürültü Azaltma
```python
# Gürültülü ortamlar için
NOISE_REDUCTION_ENABLED = True

# Temiz ortamlar için (daha hızlı)
NOISE_REDUCTION_ENABLED = False
```

## 🎮 Komutlar

### Temel Komutlar
- **"çık"**, **"çıkış"**, **"kapat"**, **"dur"** - Programı sonlandır
- **"istatistik"** - Performans bilgilerini göster

### Ses Komutları
- Normal konuşma: AI ile sohbet
- Yüksek ses: Gürültülü ortamlarda
- Alçak ses: Sessiz ortamlarda

## 🔧 Sorun Giderme

### Sık Karşılaşılan Sorunlar

#### 1. "Konuşma tespit edilemedi"
**Çözüm:**
- Mikrofon seviyesini artırın
- Daha yakın konuşun
- Arka plan gürültüsünü azaltın

#### 2. "Tanınmayan konuşmacı"
**Çözüm:**
- Kalibrasyon örneklerini yenileyin
- Hassaslık ayarını düşürün
- Aynı ortam koşullarında konuşun

#### 3. Yavaş Yanıt Süresi
**Çözüm:**
- Gürültü azaltmayı kapatın
- Ses örnekleme hızını düşürün
- Daha güçlü bilgisayar kullanın

### Hata Kodları

| Hata | Anlamı | Çözüm |
|------|--------|-------|
| `ModuleNotFoundError` | Kütüphane eksik | `pip install [kütüphane]` |
| `AudioProcessingError` | Mikrofon sorunu | Mikrofon bağlantısını kontrol edin |
| `CalibrationFailed` | Kalibrasyon başarısız | Daha sessiz ortamda tekrar deneyin |

## 📈 İleri Seviye Kullanım

### Çoklu Mikrofon Kurulumu
1. 4 adet USB mikrofon
2. Dairesel dizilim (50cm çap)
3. Beamforming aktif et:
```python
USE_BEAMFORMING = True
NUM_MICROPHONES = 4
```

### Performans İzleme
```bash
python test_multi_speaker.py
```
- Farklı ortamları test eder
- Detaylı performans raporu
- Grafik çıktıları

### Özelleştirme
```python
# Kendi VAD algoritmanız
class CustomVAD(VoiceActivityDetector):
    def is_speech(self, audio_data):
        # Özel algoritmanız
        return True

# Kendi konuşmacı tanıma modeliniz
class CustomSpeakerModel(SpeakerEmbedding):
    def get_speaker_embedding(self, audio_data):
        # Özel model
        return features
```

## 💡 İpuçları

### En İyi Performans İçin
1. **Kaliteli Donanım**: USB mikrofon + iyi hoparlör
2. **Optimum Mesafe**: 30-50cm arası
3. **Tutarlı Ortam**: Kalibrasyon ve kullanım aynı ortamda
4. **Düzenli Kalibrasyon**: Ayda bir yenileyin

### Kalabalık Ortamlarda
1. **Yönlü Mikrofon**: Arka plan gürültüsünü azaltır
2. **Yakın Konuşma**: 20-30cm mesafe
3. **Net Telaffuz**: Daha yavaş ve açık konuşun
4. **Sessiz Anlar**: Diğerleri sustuğunda konuşun

## 📞 Destek

### Topluluk Desteği
- GitHub Discussions
- Discord Sunucusu
- Reddit Topluluğu

### Dokümantasyon
- API Referansı
- Video Eğitimler
- Örnek Projeler

---

**Son Güncelleme**: 2024
**Versiyon**: 2.0
**Uyumluluk**: Windows 10+, Python 3.8+
