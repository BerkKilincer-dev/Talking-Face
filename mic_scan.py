import speech_recognition as sr
import time
import audioop

def scan_microphones():
    print("🔍 Tüm mikrofonlar taranıyor...")
    r = sr.Recognizer()
    
    working_mics = []
    
    for index, name in enumerate(sr.Microphone.list_microphone_names()):
        print(f"\n------------------------------------------------")
        print(f"Mikrofon {index}: {name}")
        try:
            with sr.Microphone(device_index=index) as source:
                print("  Erişildi. Dinleniyor (2 sn)...")
                # r.adjust_for_ambient_noise(source, duration=0.5)
                
                start_time = time.time()
                max_energy = 0
                while time.time() - start_time < 2:
                    buffer = source.stream.read(source.CHUNK)
                    energy = audioop.rms(buffer, 2)
                    if energy > max_energy:
                        max_energy = energy
                
                print(f"  Maksimum Enerji: {max_energy}")
                if max_energy > 50: # Threshold for "hearing something"
                    print("  ✅ SES ALGILANDI!")
                    working_mics.append((index, name, max_energy))
                else:
                    print("  ❌ Ses yok veya çok düşük.")
                    
        except Exception as e:
            print(f"  ⚠️ Hata: {e}")

    print("\n\n📊 SONUÇLAR:")
    if working_mics:
        print("Çalışan Mikrofonlar:")
        for index, name, energy in working_mics:
            print(f"  Index {index}: {name} (Enerji: {energy})")
    else:
        print("❌ Hiçbir mikrofondan ses alınamadı!")

if __name__ == "__main__":
    scan_microphones()
