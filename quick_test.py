"""
Hızlı Test - Sistem Çalışıyor mu Kontrol Et
"""

from advanced_audio_processing import MultiSpeakerAudioProcessor
import numpy as np

def quick_test():
    print("🧪 Hızlı Sistem Testi")
    print("=" * 30)
    
    # Sistem oluştur
    processor = MultiSpeakerAudioProcessor()
    
    # Test ses verisi oluştur (daha yüksek amplitüd)
    duration = 2  # saniye
    sample_rate = 16000
    samples = duration * sample_rate
    
    # Yüksek amplitüdlü test sinyali
    test_audio = np.random.randn(samples) * 0.5  # Daha yüksek ses
    
    print(f"📊 Test sinyali oluşturuldu: {len(test_audio)} örnek")
    print(f"   RMS Enerji: {np.sqrt(np.mean(test_audio**2)):.4f}")
    
    # VAD test
    vad_result = processor.vad.is_speech(test_audio)
    print(f"🎤 Konuşma tespiti: {vad_result}")
    
    if vad_result:
        # Konuşmacı kaydı
        success = processor.register_target_speaker(test_audio, "test_user")
        print(f"👤 Konuşmacı kaydı: {'✅ Başarılı' if success else '❌ Başarısız'}")
        
        if success:
            # Ses işleme testi
            processed, is_target, confidence = processor.process_audio(test_audio)
            print(f"🔍 Konuşmacı tanıma: {'✅' if is_target else '❌'}")
            print(f"📈 Güven skoru: {confidence:.3f}")
            
            return True
    
    return False

if __name__ == "__main__":
    success = quick_test()
    if success:
        print("\n✅ Sistem çalışıyor! Ana uygulamayı başlatabilirsiniz.")
    else:
        print("\n❌ Sistem ayarlarında sorun var. Parametreler düzenlenmeli.")
