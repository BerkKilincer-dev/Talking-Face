"""
Ses Tanıma Test Scripti - Hızlı Sorun Tespiti
"""

import speech_recognition as sr
import pyaudio

def test_microphone():
    """Mikrofon testini çalıştır"""
    print("🎤 Mikrofon Testi")
    print("=" * 30)
    
    # Mevcut mikrofonları listele
    p = pyaudio.PyAudio()
    print("📡 Mevcut mikrofonlar:")
    for i in range(p.get_device_count()):
        info = p.get_device_info_by_index(i)
        if info['maxInputChannels'] > 0:
            print(f"  {i}: {info['name']}")
    p.terminate()
    
    # Ses tanıma testi
    recognizer = sr.Recognizer()
    recognizer.energy_threshold = 300
    recognizer.dynamic_energy_threshold = True
    recognizer.pause_threshold = 0.8
    
    with sr.Microphone() as source:
        print("\n🔧 Ortam sesine ayarlanıyor...")
        recognizer.adjust_for_ambient_noise(source, duration=2)
        print(f"🔊 Ses eşiği: {recognizer.energy_threshold}")
        
        print("\n🎤 5 saniye konuşun:")
        try:
            audio = recognizer.listen(source, timeout=10, phrase_time_limit=5)
            print("✅ Ses kaydedildi!")
            
            print("🔄 Google'a gönderiliyor...")
            text = recognizer.recognize_google(audio, language="tr-TR")
            print(f"📝 Tanınan metin: '{text}'")
            
            return True, text
            
        except sr.WaitTimeoutError:
            print("❌ Zaman aşımı - Ses algılanmadı")
            return False, ""
        except sr.UnknownValueError:
            print("❌ Google ses tanıyamadı")
            return False, ""
        except Exception as e:
            print(f"❌ Hata: {e}")
            return False, ""

def main():
    print("🧪 Ses Tanıma Sistemi Testi")
    print("Bu test, temel ses tanıma işlevini kontrol eder.\n")
    
    success, text = test_microphone()
    
    if success:
        print(f"\n✅ Test başarılı! Tanınan: '{text}'")
        print("Ana uygulamayı güvenle çalıştırabilirsiniz.")
    else:
        print("\n❌ Test başarısız!")
        print("Kontrol edin:")
        print("  - Mikrofon bağlı mı?")
        print("  - Ses seviyesi yeterli mi?")
        print("  - İnternet bağlantısı var mı?")

if __name__ == "__main__":
    main()
