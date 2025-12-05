import speech_recognition as sr
import time
import numpy as np

def diagnose():
    print("🔍 Ses Tanıma Tanı Aracı")
    r = sr.Recognizer()
    r.energy_threshold = 300 # Reset to default-ish
    
    try:
        # Index 4
        mic_index = 4
        print(f"Mikrofon (Index {mic_index}) açılıyor...")
        
        with sr.Microphone(device_index=mic_index, sample_rate=44100) as source:
            print("Gürültü kalibrasyonu (1 sn)...")
            r.adjust_for_ambient_noise(source, duration=1)
            print(f"Eşik Değeri: {r.energy_threshold}")
            
            print("🔴 KAYIT BAŞLIYOR - Lütfen bir şeyler söyleyin (5 sn)...")
            audio = r.listen(source, timeout=5, phrase_time_limit=5)
            print("⏹️ Kayıt bitti.")
            
            # Save to file
            with open("debug_audio.wav", "wb") as f:
                f.write(audio.get_wav_data())
            print("💾 Ses dosyası 'debug_audio.wav' olarak kaydedildi.")
            
            # Analyze audio
            data = np.frombuffer(audio.get_raw_data(), np.int16)
            max_amp = np.max(np.abs(data))
            mean_amp = np.mean(np.abs(data))
            print(f"📊 Ses Analizi:")
            print(f"   Maksimum Genlik: {max_amp}")
            print(f"   Ortalama Genlik: {mean_amp}")
            
            if max_amp < 100:
                print("⚠️ UYARI: Ses çok düşük (Neredeyse sessiz). Mikrofon çalışmıyor olabilir.")
            
            # Attempt recognition
            print("🧠 Google STT ile tanıma deneniyor...")
            try:
                result = r.recognize_google(audio, language="tr-TR", show_all=True)
                print(f"📝 Ham Sonuç: {result}")
                
                if not result:
                    print("❌ Sonuç boş döndü (Ses duyuldu ama kelime seçilemedi).")
                else:
                    print("✅ Tanıma Başarılı!")
            except sr.UnknownValueError:
                print("❌ Hata: UnknownValueError (Ses anlaşılamadı)")
            except sr.RequestError as e:
                print(f"❌ Hata: RequestError (API hatası): {e}")
                
    except Exception as e:
        print(f"💥 Kritik Hata: {e}")

if __name__ == "__main__":
    diagnose()
