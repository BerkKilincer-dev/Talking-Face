import speech_recognition as sr
import time

def test_microphone():
    print("🎤 Mikrofon testi başlatılıyor...")
    r = sr.Recognizer()
    
    # List microphones
    print("\nMevcut Mikrofonlar:")
    for index, name in enumerate(sr.Microphone.list_microphone_names()):
        print(f"{index}: {name}")

    try:
        with sr.Microphone() as source:
            print(f"\nVarsayılan mikrofon kullanılıyor: {source}")
            print("Lütfen konuşun (Enerji seviyesi ölçülüyor)...")
            
            # Adjust for ambient noise
            print("Gürültü kalibrasyonu yapılıyor (2 saniye)...")
            r.adjust_for_ambient_noise(source, duration=2)
            print(f"Kalibrasyon sonrası eşik değeri: {r.energy_threshold}")
            
            print("\nŞimdi dinliyorum (5 saniye)...")
            start_time = time.time()
            while time.time() - start_time < 5:
                # Just read a chunk to check energy
                buffer = source.stream.read(source.CHUNK)
                # Calculate energy (simple approximation)
                import audioop
                energy = audioop.rms(buffer, 2)
                print(f"Anlık Enerji: {energy}", end='\r')
                
    except Exception as e:
        print(f"\nHata oluştu: {e}")

if __name__ == "__main__":
    test_microphone()
