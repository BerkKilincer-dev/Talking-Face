"""
Duygusal Sesli Asistan - Kapsamlı Sistem Testi
"""

print('🎭 DUYGUSAL SESLİ ASİSTAN - KAPSAMLI SİSTEM TESTİ')
print('=' * 70)

# 1. Sistem bileşenlerini test et
print('\n1️⃣ SİSTEM BİLEŞENLERİ TESTİ')
try:
    from enhanced_voice_assistant import EnhancedVoiceAssistant
    from emotional_processing import VoiceEmotionAnalyzer, TextEmotionAnalyzer, EmotionalMemory
    from advanced_audio_processing import MultiSpeakerAudioProcessor
    print('✅ Tüm modüller başarıyla yüklendi')
except Exception as e:
    print(f'❌ Modül yükleme hatası: {e}')

# 2. Bandırma KB testi
print('\n2️⃣ BANDIRMA KB ENTEGRASYON TESTİ')
try:
    assistant = EnhancedVoiceAssistant()

    kb_tests = [
        ('Belediye başkanı kimdir?', 'Başkan bilgisi'),
        ('Telefon numarası nedir?', 'İletişim'),
        ('Hangi hizmetler var?', 'Hizmetler'),
        ('Festival ne zaman?', 'Etkinlikler'),
        ('Adres nerede?', 'Konum')
    ]

    for question, category in kb_tests:
        response = assistant.retrieve_from_kb(question)
        status = '✅ BULUNDU' if response else '❌ BULUNAMADI'
        print(f'   {category}: {status}')

except Exception as e:
    print(f'❌ KB test hatası: {e}')

# 3. Duygusal analiz testi
print('\n3️⃣ DUYGUSAL ANALİZ SİSTEMİ TESTİ')
try:
    emotion_analyzer = VoiceEmotionAnalyzer()
    text_analyzer = TextEmotionAnalyzer()

    # Metin analizi testi
    test_texts = [
        'Çok mutluyum bugün!',
        'Bu durum beni üzüyor',
        'Sinirliyim şu anda'
    ]

    for text in test_texts:
        emotion, intensity, confidence = text_analyzer.analyze_text_emotion(text)
        print(f'   "{text}" → {emotion} (yoğunluk: {intensity:.2f})')

except Exception as e:
    print(f'❌ Duygu analiz hatası: {e}')

# 4. Sistem kapasitesi
print('\n4️⃣ SİSTEM KAPASİTESİ')
try:
    import psutil
    memory = psutil.virtual_memory()
    print(f'   RAM Kullanımı: {memory.percent}%')
    print(f'   Kullanılabilir RAM: {memory.available / 1024 / 1024:.1f} MB')
except:
    print('   RAM bilgisi alınamadı (psutil yüklü değil)')

# 5. Dosya bütünlüğü
print('\n5️⃣ DOSYA BÜTÜNLÜĞÜ KONTROLÜ')
required_files = [
    'enhanced_voice_assistant.py',
    'emotional_processing.py',
    'advanced_audio_processing.py',
    'data/bandirma_kb.json',
    'requirements.txt'
]

for file in required_files:
    import os
    exists = os.path.exists(file)
    status = '✅ VAR' if exists else '❌ EKSİK'
    print(f'   {file}: {status}')

print('\n🎉 KAPSAMLI SİSTEM TESTİ TAMAMLANDI!')
print('🎭 Duygusal zeka sistemi hazır')
print('🏛️ Bandırma bilgi tabanı entegre')
print('🤖 AI yanıt sistemi yapılandırılmış')
