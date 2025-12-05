import speech_recognition as sr
from gtts import gTTS
import pygame
import io
import google.generativeai as genai
import warnings
from pathlib import Path
import tempfile
import os

# Uyarıları filtrele
warnings.filterwarnings("ignore", category=UserWarning)

# Pygame mixer'ı başlat
pygame.mixer.init()


# Yapılandırma sabitleri
class Config:
    GOOGLE_API_KEY = "AIzaSyC_sDuqnvRmvbCAo8d3t1jf5mUGvEDzGyk"
    SPEAKER_WAV_PATH = Path("C:/Users/berkk/OneDrive/Masaüstü/PROJE/PROJE/FEMALE_GIZEM.mp3")
    LANGUAGE = "tr"
    MAX_RESPONSE_SENTENCES = 2
    SYSTEM_PROMPT = "Kısa ve etkili yanıt ver. En fazla 2 cümle kur."
    EXIT_COMMANDS = ["çık", "çıkış", "kapat", "dur"]


# Google Gemini AI'yı yapılandır
genai.configure(api_key=Config.GOOGLE_API_KEY)

print("🤖 Ses sistemi hazırlanıyor...")

# Telaffuz düzeltmeleri
PRONUNCIATION_CORRECTIONS = {     # ABİ BURAYA TELAFUZ DÜZELTMELERİ İÇİN KELİMELERİ HECELERE GÖRE YAZABİLİRİZ İSTEDĞİMİZ KADAR KELİME YAZABİLRİZ.
    "işler": "iş-ler",
    "durmakta": "du-rmak-ta",
}


def listen() -> str:
    """Mikrofondan ses girişini dinler ve metne çevirir."""
    recognizer = sr.Recognizer()
    
    # Daha hassas ayarlar
    recognizer.energy_threshold = 300  # Daha düşük eşik
    recognizer.dynamic_energy_threshold = True
    recognizer.pause_threshold = 0.8  # Daha kısa duraklama
    
    with sr.Microphone() as source:
        print("🎤 Dinliyorum... (Yüksek sesle konuşun)")
        print("🔧 Ortam sesine ayarlanıyor...")
        recognizer.adjust_for_ambient_noise(source, duration=1)
        print(f"🔊 Ses eşiği: {recognizer.energy_threshold}")

        try:
            # Daha uzun süre dinle
            audio = recognizer.listen(source, timeout=10, phrase_time_limit=15)
            print("✅ Ses algılandı! İşleniyor...")
        except sr.WaitTimeoutError:
            print("⏱️ Zaman aşımı: Konuşma algılanmadı. Daha yüksek sesle konuşmayı deneyin.")
            return ""

    try:
        text = recognizer.recognize_google(audio, language="tr-TR")
        print(f"📝 Algılanan: '{text}'")
        return text
    except sr.UnknownValueError:
        print("🔇 Anlaşılamayan ses - Daha net konuşmayı deneyin")
        return ""
    except Exception as e:
        print(f"❌ Ses tanıma hatası: {e}")
        return ""


def get_response(question: str) -> str:
    """Google Gemini AI kullanarak soruya yanıt alır."""
    prompt = f"{Config.SYSTEM_PROMPT}\nSoru: {question}\nCevap:"

    try:
        model = genai.GenerativeModel("models/gemini-1.5-flash")
        response = model.generate_content(prompt)
        text = response.text.strip()

        # Yanıtı belirtilen maksimum cümle sayısına kısıtla
        sentences = text.split('. ')
        return '. '.join(sentences[:Config.MAX_RESPONSE_SENTENCES]).strip()
    except Exception as e:
        print(f"🤖 AI yanıt alınırken hata: {e}")
        return "Üzgünüm, bir hata oluştu. Lütfen tekrar deneyin."


def fix_pronunciation(text: str) -> str:
    """Metindeki belirli kelimelerin telaffuzunu düzeltir."""
    for wrong, correct in PRONUNCIATION_CORRECTIONS.items():
        text = text.replace(wrong, correct)
    return text


def speak(text: str) -> None:
    """Metni seslendirir."""
    if not text:
        return

    text = fix_pronunciation(text)

    try:
        # Google TTS ile ses oluştur
        tts = gTTS(text=text, lang=Config.LANGUAGE, slow=False)
        
        # Geçici dosya oluştur
        tmp_file = tempfile.NamedTemporaryFile(delete=False, suffix='.mp3')
        tmp_file.close()  # Dosyayı kapat ki TTS yazabilsin
        
        tts.save(tmp_file.name)
        
        # Pygame ile çal
        pygame.mixer.music.load(tmp_file.name)
        pygame.mixer.music.play()
        
        # Çalma bitene kadar bekle
        while pygame.mixer.music.get_busy():
            pygame.time.wait(100)
            
        # Geçici dosyayı temizle
        try:
            os.unlink(tmp_file.name)
        except:
            pass  # Dosya silinemezse devam et
            
    except Exception as e:
        print(f"🔊 Seslendirme hatası: {e}")


def main():
    print("🤖 Asistan başlatıldı. Konuşmaya başlayabilirsiniz...")
    print(f"Çıkış komutları: {', '.join(Config.EXIT_COMMANDS)}")

    while True:
        user_input = listen()

        if not user_input:
            continue

        if any(cmd in user_input.lower() for cmd in Config.EXIT_COMMANDS):
            print("👋 Görüşmek üzere!")
            break

        print(f"🧑 Kullanıcı: {user_input}")
        reply = get_response(user_input)

        if reply:
            print(f"🤖 Asistan: {reply}")
            speak(reply)
        else:
            print("🤖 Yanıt alınamadı.")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n👋 Program kullanıcı tarafından sonlandırıldı.")
    except Exception as e:
        print(f"❌ Beklenmeyen bir hata oluştu: {e}")