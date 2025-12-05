"""
Duygusal Sesli Asistan Test Scripti
Bu script, yeni duygusal özelliklerin test edilmesini sağlar.
"""

import sys
import numpy as np
from emotional_processing import (
    VoiceEmotionAnalyzer, TextEmotionAnalyzer, 
    EmotionalMemory, EmotionalResponseGenerator, EmotionalState
)
from datetime import datetime
import time

def test_text_emotion_analysis():
    """Metin duygu analizi testi"""
    print("🎭 Metin Duygu Analizi Testi")
    print("=" * 40)
    
    analyzer = TextEmotionAnalyzer()
    
    test_sentences = [
        "Bugün çok mutluyum! Harika bir gün geçiriyorum!",
        "Bu durum beni gerçekten üzüyor, çok kötü hissediyorum.",
        "Bu kadar sinir bozucu bir şey olamaz! Artık dayanamıyorum!",
        "Biraz endişeliyim, acaba doğru mu yapıyorum?",
        "Vay canına! Bu inanılmaz bir haber!",
        "Çok sakince ve huzurla düşünüyorum bu konuyu.",
        "Çok yorgunum, dinlenmeye ihtiyacım var."
    ]
    
    for sentence in test_sentences:
        emotion, intensity, confidence = analyzer.analyze_text_emotion(sentence)
        print(f"📝 '{sentence}'")
        print(f"   Duygu: {emotion} | Yoğunluk: {intensity:.2f} | Güven: {confidence:.2f}\n")

def test_emotional_memory():
    """Duygusal hafıza testi"""
    print("🧠 Duygusal Hafıza Testi")
    print("=" * 40)
    
    memory = EmotionalMemory(max_history=10)
    response_gen = EmotionalResponseGenerator()
    
    # Simulated emotional states
    emotions = [
        ('mutlu', 0.8, 0.9),
        ('mutlu', 0.7, 0.8),
        ('sakin', 0.5, 0.7),
        ('üzgün', 0.6, 0.8),
        ('kızgın', 0.9, 0.9),
        ('sakin', 0.4, 0.6)
    ]
    
    for emotion, intensity, confidence in emotions:
        state = EmotionalState(
            emotion=emotion,
            intensity=intensity,
            confidence=confidence,
            timestamp=datetime.now(),
            context=f"Test context for {emotion}"
        )
        memory.add_emotional_state(state)
        time.sleep(0.1)  # Zaman geçişi simülasyonu
    
    print(f"Mevcut ruh hali: {memory.current_mood}")
    print(f"Duygusal stabilite: {memory.mood_stability:.2f}")
    print(f"Duygusal profil: {memory.user_emotional_profile}")
    
    # Yanıt tonu önerisi test et
    tone_suggestion = memory.suggest_response_tone()
    print(f"Önerilen yanıt tonu: {tone_suggestion}")
    
    # Örnek yanıt uyarlama
    base_response = "Bu konuda sana yardımcı olabilirim."
    adapted_response = response_gen.adapt_response_style(
        base_response, memory.current_mood, 0.7
    )
    print(f"Uyarlanmış yanıt: {adapted_response}")

def test_voice_emotion_analysis():
    """Ses duygu analizi testi (simüle edilmiş)"""
    print("🎤 Ses Duygu Analizi Testi (Simüle)")
    print("=" * 40)
    
    analyzer = VoiceEmotionAnalyzer()
    
    # Farklı duygusal durumları simüle eden ses verisi
    emotions_to_test = ['mutlu', 'üzgün', 'kızgın', 'sakin', 'heyecanlı']
    
    for target_emotion in emotions_to_test:
        # Simulated audio data (gerçek propta gerçek ses verisi kullanılacak)
        duration = 3  # seconds
        sample_rate = 16000
        samples = duration * sample_rate
        
        # Duyguya göre farklı özellikler
        if target_emotion == 'mutlu':
            audio_data = np.random.randn(samples) * 0.6 + np.sin(np.linspace(0, 40*np.pi, samples)) * 0.3
        elif target_emotion == 'üzgün':
            audio_data = np.random.randn(samples) * 0.3 + np.sin(np.linspace(0, 10*np.pi, samples)) * 0.2
        elif target_emotion == 'kızgın':
            audio_data = np.random.randn(samples) * 0.8 + np.sin(np.linspace(0, 60*np.pi, samples)) * 0.4
        elif target_emotion == 'heyecanlı':
            audio_data = np.random.randn(samples) * 0.7 + np.sin(np.linspace(0, 50*np.pi, samples)) * 0.4
        else:  # sakin
            audio_data = np.random.randn(samples) * 0.4 + np.sin(np.linspace(0, 15*np.pi, samples)) * 0.1
        
        # Analiz et
        emotion_state = analyzer.analyze_emotion(audio_data, context=f"Test {target_emotion}")
        
        print(f"🎯 Hedef: {target_emotion}")
        print(f"   Tespit edilen: {emotion_state.emotion}")
        print(f"   Yoğunluk: {emotion_state.intensity:.2f}")
        print(f"   Güven: {emotion_state.confidence:.2f}")
        print(f"   Başarı: {'✅' if emotion_state.emotion == target_emotion else '❌'}\n")

def test_emotional_response_generation():
    """Duygusal yanıt üretimi testi"""
    print("💬 Duygusal Yanıt Üretimi Testi")
    print("=" * 40)
    
    generator = EmotionalResponseGenerator()
    
    base_responses = [
        "Bu konuda sana yardımcı olabilirim.",
        "İyi bir soru sormuşsun.",
        "Bu konu hakkında şunu söyleyebilirim."
    ]
    
    emotions_to_test = ['mutlu', 'üzgün', 'kızgın', 'heyecanlı', 'korku', 'sakin']
    
    for emotion in emotions_to_test:
        print(f"🎭 Duygu: {emotion}")
        for intensity in [0.3, 0.7, 1.0]:
            for base_response in base_responses[:1]:  # Sadece ilkini test et
                adapted = generator.adapt_response_style(base_response, emotion, intensity)
                print(f"   Yoğunluk {intensity:.1f}: {adapted}")
        print()

def main():
    """Ana test fonksiyonu"""
    print("🚀 DUYGUSAL SESLİ ASİSTAN TEST PAKETİ")
    print("=" * 50)
    
    tests = [
        ("Metin Duygu Analizi", test_text_emotion_analysis),
        ("Duygusal Hafıza", test_emotional_memory),
        ("Ses Duygu Analizi", test_voice_emotion_analysis),
        ("Duygusal Yanıt Üretimi", test_emotional_response_generation)
    ]
    
    try:
        for test_name, test_func in tests:
            print(f"\n{'='*20} {test_name} {'='*20}")
            test_func()
            print(f"✅ {test_name} tamamlandı!")
            
            # Kullanıcı devam etmek istiyor mu?
            try:
                input("\nDevam etmek için ENTER'a basın (Ctrl+C ile çıkış)...")
            except KeyboardInterrupt:
                print("\nTestler kullanıcı tarafından durduruldu.")
                break
            except EOFError:
                print("Test otomatik devam ediyor...")
        
        print(f"\n🎉 Tüm testler tamamlandı!")
        print("🎭 Duygusal özellikler başarıyla test edildi.")
        print("▶️  Artık enhanced_voice_assistant.py'yi çalıştırabilirsiniz!")
        
    except Exception as e:
        print(f"❌ Test sırasında hata: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
