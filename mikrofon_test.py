import speech_recognition as sr
import pyaudio

# Mevcut ses cihazlarını listele
print("📡 Mevcut ses cihazları:")
p = pyaudio.PyAudio()
for i in range(p.get_device_count()):
    info = p.get_device_info_by_index(i)
    print(f"Cihaz {i}: {info['name']} - Giriş kanalları: {info['maxInputChannels']}")
p.terminate()

print("\n🎤 Mikrofon testi başlıyor...")
print("5 saniye boyunca konuş:")

recognizer = sr.Recognizer()
with sr.Microphone() as source:
    print("🔧 Ortam sesine ayarlama...")
    recognizer.adjust_for_ambient_noise(source, duration=1)
    print(f"🔊 Ortam ses seviyesi: {recognizer.energy_threshold}")
    
    print("🎤 ŞİMDİ KONUŞ!")
    try:
        audio = recognizer.listen(source, timeout=10, phrase_time_limit=5)
        print("✅ Ses algılandı! Metne çevriliyor...")
        
        text = recognizer.recognize_google(audio, language="tr-TR")
        print(f"📝 Algılanan metin: {text}")
        
    except sr.WaitTimeoutError:
        print("❌ Zaman aşımı - Ses algılanmadı")
    except sr.UnknownValueError:
        print("❌ Ses anlaşılamadı")
    except Exception as e:
        print(f"❌ Hata: {e}")

