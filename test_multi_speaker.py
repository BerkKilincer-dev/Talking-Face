"""
Çoklu Konuşmacı Test Senaryoları
Bu script farklı ortamlarda sistemin performansını test eder.
"""

import numpy as np
import time
import threading
from enhanced_voice_assistant import EnhancedVoiceAssistant
from advanced_audio_processing import MultiSpeakerAudioProcessor
import matplotlib.pyplot as plt
from collections import defaultdict
import json
from datetime import datetime


class MultiSpeakerTester:
    """Çoklu konuşmacı test sınıfı"""
    
    def __init__(self):
        self.processor = MultiSpeakerAudioProcessor()
        self.test_results = defaultdict(list)
        self.test_scenarios = {
            "quiet_room": "Sessiz oda",
            "office_noise": "Ofis gürültüsü",
            "cafe_environment": "Kafe ortamı",
            "multiple_speakers": "Çoklu konuşmacı",
            "background_music": "Arka plan müziği"
        }
    
    def generate_test_audio(self, scenario: str, duration: int = 5) -> np.ndarray:
        """Test için simüle edilmiş ses verisi oluştur"""
        sample_rate = 16000
        samples = sample_rate * duration
        
        if scenario == "quiet_room":
            # Temiz konuşma + minimal gürültü
            speech = np.random.randn(samples) * 0.8
            noise = np.random.randn(samples) * 0.05
            return speech + noise
            
        elif scenario == "office_noise":
            # Konuşma + klavye sesleri + klima
            speech = np.random.randn(samples) * 0.8
            keyboard_noise = np.random.poisson(0.1, samples) * 0.3
            ac_noise = np.sin(2 * np.pi * 60 * np.linspace(0, duration, samples)) * 0.1
            return speech + keyboard_noise + ac_noise
            
        elif scenario == "cafe_environment":
            # Konuşma + arka plan konuşmaları + müzik
            main_speech = np.random.randn(samples) * 0.8
            background_chatter = np.random.randn(samples) * 0.4
            background_music = np.sin(2 * np.pi * 440 * np.linspace(0, duration, samples)) * 0.2
            return main_speech + background_chatter + background_music
            
        elif scenario == "multiple_speakers":
            # Ana konuşmacı + 2-3 diğer konuşmacı
            main_speaker = np.random.randn(samples) * 0.8
            speaker2 = np.random.randn(samples) * 0.6
            speaker3 = np.random.randn(samples) * 0.5
            # Farklı zamanlarda konuşma simülasyonu
            speaker2[samples//3:] = 0
            speaker3[:samples//3] = 0
            speaker3[2*samples//3:] = 0
            return main_speaker + speaker2 + speaker3
            
        elif scenario == "background_music":
            # Konuşma + müzik
            speech = np.random.randn(samples) * 0.8
            music = np.sin(2 * np.pi * 440 * np.linspace(0, duration, samples)) * 0.3
            music += np.sin(2 * np.pi * 880 * np.linspace(0, duration, samples)) * 0.2
            return speech + music
        
        else:
            return np.random.randn(samples) * 0.8
    
    def test_scenario(self, scenario: str, num_tests: int = 10) -> dict:
        """Belirli bir senaryoyu test et"""
        print(f"\n🧪 Test Senaryosu: {self.test_scenarios[scenario]}")
        print("=" * 50)
        
        results = {
            "scenario": scenario,
            "total_tests": num_tests,
            "successful_detections": 0,
            "average_confidence": 0.0,
            "processing_times": [],
            "confidence_scores": []
        }
        
        for i in range(num_tests):
            print(f"Test {i+1}/{num_tests}...", end=" ")
            
            # Test ses verisi oluştur
            test_audio = self.generate_test_audio(scenario)
            
            # İşleme zamanını ölç
            start_time = time.time()
            processed_audio, is_target, confidence = self.processor.process_audio(test_audio)
            processing_time = time.time() - start_time
            
            results["processing_times"].append(processing_time)
            results["confidence_scores"].append(confidence)
            
            if is_target and confidence > 0.5:
                results["successful_detections"] += 1
                print("✅")
            else:
                print(f"❌ (güven: {confidence:.2f})")
        
        # İstatistikleri hesapla
        results["success_rate"] = results["successful_detections"] / num_tests
        results["average_confidence"] = np.mean(results["confidence_scores"])
        results["average_processing_time"] = np.mean(results["processing_times"])
        
        return results
    
    def run_all_tests(self, num_tests_per_scenario: int = 5) -> dict:
        """Tüm test senaryolarını çalıştır"""
        print("🚀 Çoklu Konuşmacı Test Paketi Başlatılıyor")
        print("=" * 60)
        
        all_results = {}
        
        # Önce hedef konuşmacıyı kaydet (simüle edilmiş)
        sample_audio = self.generate_test_audio("quiet_room", duration=3)
        self.processor.register_target_speaker(sample_audio, "test_speaker")
        
        for scenario_key, scenario_name in self.test_scenarios.items():
            results = self.test_scenario(scenario_key, num_tests_per_scenario)
            all_results[scenario_key] = results
            
            # Sonuçları yazdır
            print(f"\n📊 {scenario_name} Sonuçları:")
            print(f"   Başarı oranı: {results['success_rate']*100:.1f}%")
            print(f"   Ortalama güven: {results['average_confidence']:.2f}")
            print(f"   Ortalama işleme süresi: {results['average_processing_time']*1000:.1f}ms")
        
        return all_results
    
    def generate_report(self, results: dict, save_file: str = None):
        """Test sonuçlarından rapor oluştur"""
        report = {
            "test_date": datetime.now().isoformat(),
            "summary": {
                "total_scenarios": len(results),
                "overall_success_rate": np.mean([r["success_rate"] for r in results.values()]),
                "overall_avg_confidence": np.mean([r["average_confidence"] for r in results.values()]),
                "overall_avg_processing_time": np.mean([r["average_processing_time"] for r in results.values()])
            },
            "detailed_results": results
        }
        
        print("\n📋 TEST RAPORU")
        print("=" * 60)
        print(f"Test Tarihi: {report['test_date']}")
        print(f"Toplam Senaryo: {report['summary']['total_scenarios']}")
        print(f"Genel Başarı Oranı: {report['summary']['overall_success_rate']*100:.1f}%")
        print(f"Genel Ortalama Güven: {report['summary']['overall_avg_confidence']:.2f}")
        print(f"Genel Ortalama İşleme Süresi: {report['summary']['overall_avg_processing_time']*1000:.1f}ms")
        
        # En iyi ve en kötü performans
        best_scenario = max(results.keys(), key=lambda k: results[k]["success_rate"])
        worst_scenario = min(results.keys(), key=lambda k: results[k]["success_rate"])
        
        print(f"\n🏆 En İyi Performans: {self.test_scenarios[best_scenario]} ({results[best_scenario]['success_rate']*100:.1f}%)")
        print(f"⚠️  En Zor Senaryo: {self.test_scenarios[worst_scenario]} ({results[worst_scenario]['success_rate']*100:.1f}%)")
        
        # Öneriler
        print(f"\n💡 ÖNERİLER:")
        if report['summary']['overall_success_rate'] < 0.7:
            print("   - Konuşmacı kalibrasyonu iyileştirilebilir")
            print("   - Gürültü azaltma parametreleri ayarlanabilir")
        
        if report['summary']['overall_avg_processing_time'] > 0.5:
            print("   - İşleme süresini azaltmak için optimizasyon gerekli")
        
        if results['multiple_speakers']['success_rate'] < 0.6:
            print("   - Çoklu konuşmacı ortamında beamforming geliştirilebilir")
        
        # Dosyaya kaydet
        if save_file:
            with open(save_file, 'w', encoding='utf-8') as f:
                json.dump(report, f, ensure_ascii=False, indent=2)
            print(f"\n💾 Rapor kaydedildi: {save_file}")
        
        return report
    
    def create_performance_chart(self, results: dict, save_path: str = None):
        """Performans grafiği oluştur"""
        try:
            scenarios = list(results.keys())
            success_rates = [results[s]["success_rate"] * 100 for s in scenarios]
            avg_confidences = [results[s]["average_confidence"] * 100 for s in scenarios]
            
            fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 6))
            
            # Başarı oranları grafiği
            ax1.bar(scenarios, success_rates, color='skyblue', alpha=0.7)
            ax1.set_title('Senaryo Başarı Oranları')
            ax1.set_ylabel('Başarı Oranı (%)')
            ax1.set_xticklabels([self.test_scenarios[s][:10] for s in scenarios], rotation=45)
            ax1.grid(True, alpha=0.3)
            
            # Güven skorları grafiği
            ax2.bar(scenarios, avg_confidences, color='lightcoral', alpha=0.7)
            ax2.set_title('Ortalama Güven Skorları')
            ax2.set_ylabel('Güven Skoru (%)')
            ax2.set_xticklabels([self.test_scenarios[s][:10] for s in scenarios], rotation=45)
            ax2.grid(True, alpha=0.3)
            
            plt.tight_layout()
            
            if save_path:
                plt.savefig(save_path, dpi=300, bbox_inches='tight')
                print(f"📊 Grafik kaydedildi: {save_path}")
            else:
                plt.show()
                
        except ImportError:
            print("⚠️ Matplotlib kurulu değil. Grafik oluşturulamadı.")
            print("Kurmak için: pip install matplotlib")


def main():
    """Ana test fonksiyonu"""
    print("🧪 Çoklu Konuşmacı Sistem Testi")
    print("Bu test, sisteminizin farklı ortamlardaki performansını ölçer.")
    
    tester = MultiSpeakerTester()
    
    # Test sayısını kullanıcıdan al
    try:
        num_tests = int(input("Her senaryo için kaç test yapılsın? (varsayılan: 5): ") or "5")
    except ValueError:
        num_tests = 5
    
    print(f"\n🚀 {num_tests} test/senaryo ile başlatılıyor...")
    
    # Testleri çalıştır
    results = tester.run_all_tests(num_tests)
    
    # Rapor oluştur
    report_file = f"test_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    tester.generate_report(results, report_file)
    
    # Grafik oluşturmayı teklif et
    create_chart = input("\nPerformans grafiği oluşturulsun mu? (e/h): ").lower().strip()
    if create_chart in ['e', 'evet', 'yes', 'y']:
        chart_file = f"performance_chart_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
        tester.create_performance_chart(results, chart_file)


if __name__ == "__main__":
    main()
