"""
Bandırma KB Test Scripti
"""

from enhanced_voice_assistant import EnhancedVoiceAssistant

def test_bandirma_kb():
    """Bandırma KB'ını test et"""
    print("🏛️ Bandırma Belediyesi KB Test Aracı")
    print("=" * 50)
    
    # Asistan oluştur
    assistant = EnhancedVoiceAssistant()
    
    # Test soruları
    test_questions = [
        "Bandırma belediye başkanı kimdir?",
        "Bandırma belediyesi telefon numarası nedir?", 
        "E-belediye hizmetleri neler?",
        "Bandırma festivali ne zaman?",
        "Bandırma belediyesi adresi nerede?",
        "Temizlik hizmetleri",
        "Park ve bahçe işleri",
        "Ulaşım bilgileri",
        "Merhaba nasılsın"  # Bu KB'da olmayacak
    ]
    
    for i, question in enumerate(test_questions, 1):
        print(f"\n{i}. 🤔 Soru: '{question}'")
        
        # KB'dan yanıt al
        kb_result = assistant.retrieve_from_kb(question)
        
        if kb_result:
            print(f"   ✅ KB Sonucu: {kb_result[:100]}...")
            
            # Tam yanıt al
            full_response = assistant.get_response(question)
            print(f"   💬 Tam Yanıt: {full_response}")
        else:
            print(f"   ❌ KB'da bulunamadı")
            
            # Duygusal yanıt al
            emotional_response = assistant.get_response(question)
            print(f"   🎭 Duygusal Yanıt: {emotional_response}")
        
        print("-" * 80)
    
    print("\n🎉 Test tamamlandı!")

if __name__ == "__main__":
    test_bandirma_kb()
