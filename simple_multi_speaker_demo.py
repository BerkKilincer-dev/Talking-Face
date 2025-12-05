"""
Basit Çoklu Konuşmacı Demonstrasyonu
Bu script, kalabalık ortam sisteminin basit bir demosunu gösterir.
"""

import numpy as np
import time
from advanced_audio_processing import MultiSpeakerAudioProcessor
# import matplotlib.pyplot as plt  # Opsiyonel - grafik için

def create_demo_audio():
    """Demo için basit ses verisi oluştur"""
    duration = 3  # saniye
    sample_rate = 16000
    samples = duration * sample_rate
    
    # Ana konuşmacı (hedef)
    main_speaker = np.random.randn(samples) * 0.8
    
    # Gürültülü ortam (kalabalık + arka plan)
    noisy_environment = np.random.randn(samples) * 0.4
    
    return main_speaker, noisy_environment, sample_rate

def demo_speaker_recognition():
    """Konuşmacı tanıma demosunu çalıştır"""
    print("🎤 Çoklu Konuşmacı Tanıma Demosu")
    print("=" * 40)
    
    # Ses işleme sistemi oluştur
    processor = MultiSpeakerAudioProcessor()
    
    # Demo ses verileri oluştur
    print("📊 Demo ses verileri oluşturuluyor...")
    main_speaker, noisy_env, sample_rate = create_demo_audio()
    
    # 1. Hedef konuşmacıyı kaydet
    print("\n1️⃣ Hedef konuşmacı kaydediliyor...")
    success = processor.register_target_speaker(main_speaker, "demo_user")
    
    if not success:
        print("❌ Konuşmacı kaydı başarısız!")
        return
    
    # 2. Farklı ses senaryolarını test et
    scenarios = {
        "Temiz Ses": main_speaker,
        "Hafif Gürültülü": main_speaker + noisy_env * 0.2,
        "Orta Gürültülü": main_speaker + noisy_env * 0.5,
        "Çok Gürültülü": main_speaker + noisy_env * 0.8,
        "Sadece Gürültü": noisy_env
    }
    
    print("\n2️⃣ Farklı ortamlar test ediliyor...")
    results = {}
    
    for scenario_name, audio_data in scenarios.items():
        print(f"\n🧪 Test: {scenario_name}")
        
        # Ses işleme
        start_time = time.time()
        processed_audio, is_target, confidence = processor.process_audio(audio_data)
        processing_time = time.time() - start_time
        
        # Sonuçları kaydet
        results[scenario_name] = {
            'is_target': is_target,
            'confidence': confidence,
            'processing_time': processing_time
        }
        
        # Sonucu göster
        status = "✅ TANINDI" if is_target else "❌ TANINAMADI"
        print(f"   Sonuç: {status}")
        print(f"   Güven: {confidence:.2f}")
        print(f"   Süre: {processing_time*1000:.1f}ms")
    
    # 3. Sonuçları özetle
    print("\n📋 DEMO SONUÇLARI")
    print("=" * 40)
    
    successful_recognitions = sum(1 for r in results.values() if r['is_target'])
    total_tests = len(results)
    success_rate = successful_recognitions / total_tests * 100
    
    print(f"Toplam Test: {total_tests}")
    print(f"Başarılı Tanıma: {successful_recognitions}")
    print(f"Başarı Oranı: {success_rate:.1f}%")
    
    avg_confidence = np.mean([r['confidence'] for r in results.values() if r['is_target']])
    avg_processing_time = np.mean([r['processing_time'] for r in results.values()])
    
    print(f"Ortalama Güven: {avg_confidence:.2f}")
    print(f"Ortalama İşleme Süresi: {avg_processing_time*1000:.1f}ms")
    
    # 4. Detaylı sonuçları göster
    print(f"\n📊 DETAYLI SONUÇLAR:")
    for scenario, result in results.items():
        status_icon = "✅" if result['is_target'] else "❌"
        print(f"  {status_icon} {scenario:<15}: Güven {result['confidence']:.2f}, Süre {result['processing_time']*1000:.0f}ms")
    
    return results

def create_performance_visualization(results):
    """Performans görselleştirmesi oluştur"""
    try:
        import matplotlib.pyplot as plt
        
        scenarios = list(results.keys())
        confidences = [results[s]['confidence'] for s in scenarios]
        processing_times = [results[s]['processing_time'] * 1000 for s in scenarios]  # ms
        
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))
        
        # Güven skorları
        colors = ['green' if results[s]['is_target'] else 'red' for s in scenarios]
        ax1.bar(scenarios, confidences, color=colors, alpha=0.7)
        ax1.set_title('Konuşmacı Tanıma Güven Skorları')
        ax1.set_ylabel('Güven Skoru')
        ax1.set_ylim(0, 1)
        ax1.tick_params(axis='x', rotation=45)
        ax1.grid(True, alpha=0.3)
        
        # İşleme süreleri
        ax2.bar(scenarios, processing_times, color='skyblue', alpha=0.7)
        ax2.set_title('İşleme Süreleri')
        ax2.set_ylabel('Süre (ms)')
        ax2.tick_params(axis='x', rotation=45)
        ax2.grid(True, alpha=0.3)
        
        plt.tight_layout()
        
        # Dosyaya kaydet
        filename = f"demo_results_{int(time.time())}.png"
        plt.savefig(filename, dpi=300, bbox_inches='tight')
        print(f"\n📈 Grafik kaydedildi: {filename}")
        
        # Göster
        plt.show()
        
    except ImportError:
        print("⚠️ Matplotlib kurulu değil. Grafik oluşturulamadı.")
        print("Kurmak için: pip install matplotlib")

def main():
    """Ana demo fonksiyonu"""
    print("🚀 Çoklu Konuşmacı Sistem Demosu Başlatılıyor")
    print("Bu demo, sistemin kalabalık ortamlarda nasıl çalıştığını gösterir.")
    print("Demo veriler kullanılacak - gerçek mikrofon gerekmiyor.\n")
    
    try:
        input("Başlamak için ENTER'a basın...")
    except EOFError:
        print("Demo otomatik başlatılıyor...")
    
    # Demo çalıştır
    results = demo_speaker_recognition()
    
    # Görselleştirme teklifi
    try:
        create_viz = input("\nPerformans grafiği oluşturulsun mu? (e/h): ").lower().strip()
        if create_viz in ['e', 'evet', 'yes', 'y']:
            create_performance_visualization(results)
    except EOFError:
        print("Grafik oluşturma atlandı.")
    
    print("\n🎉 Demo tamamlandı!")
    print("Gerçek kullanım için 'enhanced_voice_assistant.py' çalıştırın.")

if __name__ == "__main__":
    main()
