import google.generativeai as genai
from gtts import gTTS
import pygame
import tempfile
import os

# Google Gemini AI'yı yapılandır
genai.configure(api_key="AIzaSyC_sDuqnvRmvbCAo8d3t1jf5mUGvEDzGyk")

# Pygame mixer'ı başlat
pygame.mixer.init()

def speak(text: str):
    """Metni seslendirir."""
    try:
        tts = gTTS(text=text, lang="tr", slow=False)
        
        tmp_file = tempfile.NamedTemporaryFile(delete=False, suffix='.mp3')
        tmp_file.close()  # Dosyayı kapat ki TTS yazabilsin
        
        tts.save(tmp_file.name)
        
        pygame.mixer.music.load(tmp_file.name)
        pygame.mixer.music.play()
        
        while pygame.mixer.music.get_busy():
            pygame.time.wait(100)
            
        try:
            os.unlink(tmp_file.name)
        except:
            pass
            
    except Exception as e:
        print(f"🔊 Seslendirme hatası: {e}")

def get_response(question: str) -> str:
    """Google Gemini AI kullanarak soruya yanıt alır."""
    try:
        model = genai.GenerativeModel("models/gemini-1.5-flash")
        response = model.generate_content(f"Kısa ve etkili yanıt ver. En fazla 2 cümle kur.\nSoru: {question}\nCevap:")
        return response.text.strip()
    except Exception as e:
        print(f"🤖 AI yanıt alınırken hata: {e}")
        return "Üzgünüm, bir hata oluştu."

print("🤖 Klavye Test Asistanı Başlatıldı!")
print("💬 Sorunuzu yazın (çıkmak için 'çık' yazın):")

while True:
    user_input = input("\n👤 Siz: ").strip()
    
    if user_input.lower() in ["çık", "çıkış", "kapat", "dur"]:
        print("👋 Görüşmek üzere!")
        break
    
    if user_input:
        print("🤖 Düşünüyorum...")
        reply = get_response(user_input)
        print(f"🤖 Asistan: {reply}")
        
        # Sesli yanıt
        speak(reply)
    else:
        print("❓ Lütfen bir şey yazın.")
