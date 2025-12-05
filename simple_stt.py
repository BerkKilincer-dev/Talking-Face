import speech_recognition as sr

def simple_test():
    r = sr.Recognizer()
    # Disable dynamic energy threshold to see if manual setting helps
    r.dynamic_energy_threshold = False
    r.energy_threshold = 4000 # Moderate starting point
    
    # Use the index we found "working" (Index 4 or 5)
    mic_index = 4
    
    print(f"🎤 Basit Test Başlatılıyor (Index {mic_index})...")
    
    try:
        with sr.Microphone(device_index=mic_index, sample_rate=16000) as source:
            print("Gürültü kalibrasyonu yapılıyor (1 sn)...")
            r.adjust_for_ambient_noise(source, duration=1)
            print(f"Kalibre edilen eşik: {r.energy_threshold}")
            
            print("🗣️ Lütfen bir şey söyleyin...")
            audio = r.listen(source, timeout=10, phrase_time_limit=5)
            print("✅ Ses alındı, tanınıyor...")
            
            try:
                text = r.recognize_google(audio, language="tr-TR")
                print(f"🎉 Sonuç: {text}")
            except sr.UnknownValueError:
                print("❌ Anlaşılamadı (UnknownValueError)")
            except sr.RequestError as e:
                print(f"❌ API Hatası: {e}")
                
    except Exception as e:
        print(f"💥 Hata: {e}")

if __name__ == "__main__":
    simple_test()
