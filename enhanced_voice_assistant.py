"""
Basitleştirilmiş Sesli Asistan
Gereksiz karmaşıklıklardan arındırılmış, güvenilir bir sürüm.
"""

import os
import json
import re
import tempfile
import warnings
from pathlib import Path
from typing import Optional

import google.generativeai as genai  # type: ignore
import pygame  # type: ignore
import speech_recognition as sr  # type: ignore
from dotenv import load_dotenv  # type: ignore
from gtts import gTTS  # type: ignore


load_dotenv()
warnings.filterwarnings("ignore", category=UserWarning)


class AssistantConfig:
    """Sesli asistan yapılandırması."""

    GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY", "")
    LANGUAGE = os.getenv("ASSISTANT_LANGUAGE", "tr")
    SYSTEM_PROMPT = "Kısa, doğal ve en fazla iki cümlelik yanıt ver."
    MAX_RESPONSE_SENTENCES = 2
    EXIT_COMMANDS = ["çık", "çıkış", "kapat", "dur"]
    KB_PATH = Path(__file__).parent / "data" / "bandirma_kb.json"
    LISTEN_TIMEOUT = 12
    PHRASE_LIMIT = 15

    @classmethod
    def validate(cls) -> bool:
        if not cls.GOOGLE_API_KEY:
            print("⚠️  GOOGLE_API_KEY bulunamadı. AI yanıtları devre dışı kalacak.")
            return False
        return True


class VoiceAssistant:
    """Basit ve güvenilir sesli asistan."""

    def __init__(self) -> None:
        self.config = AssistantConfig()
        self.api_available = self.config.validate()
        self.model = self._init_ai_model() if self.api_available else None
        self.recognizer = self._create_recognizer()
        self.kb_entries = self._load_kb()
        self.audio_initialized = self._init_audio_output()

    def _create_recognizer(self) -> sr.Recognizer:
        recognizer = sr.Recognizer()
        recognizer.energy_threshold = 300
        recognizer.dynamic_energy_threshold = True
        recognizer.pause_threshold = 0.7
        return recognizer

    def _init_audio_output(self) -> bool:
        try:
            pygame.mixer.init()
            return True
        except Exception as error:  # pragma: no cover - donanım bağımlı
            print(f"⚠️  Ses çıkışı başlatılamadı: {error}")
            return False

    def _init_ai_model(self) -> Optional[genai.GenerativeModel]:
        try:
            genai.configure(api_key=self.config.GOOGLE_API_KEY)
            return genai.GenerativeModel(
                model_name="gemini-1.5-flash",
                generation_config={
                    "temperature": 0.7,
                    "max_output_tokens": 200,
                    "top_p": 0.8,
                },
            )
        except Exception as error:
            print(f"⚠️  AI modeli başlatılamadı: {error}")
            return None

    def _load_kb(self) -> list[dict]:
        path = self.config.KB_PATH
        if not path.exists():
            return []
        try:
            with path.open("r", encoding="utf-8") as handle:
                data = json.load(handle)
                return data if isinstance(data, list) else []
        except Exception as error:
            print(f"⚠️  Bilgi tabanı okunamadı: {error}")
            return []

    def _simple_tokenize(self, text: str) -> set[str]:
        cleaned = re.sub(r"[^a-zçğıöşü0-9\s]", " ", text.lower())
        return {token for token in cleaned.split() if token}

    def retrieve_from_kb(self, question: str) -> str:
        if not self.kb_entries or not question:
            return ""
        question_tokens = self._simple_tokenize(question)
        best_match: Optional[dict] = None
        best_score = 0

        for entry in self.kb_entries:
            title = entry.get("title", "")
            content = entry.get("content", "")
            tags = " ".join(entry.get("tags", []))
            tokens = self._simple_tokenize(f"{title} {content} {tags}")
            score = len(tokens & question_tokens)
            if score > best_score:
                best_score = score
                best_match = entry

        if best_match and best_score >= 2:
            return str(best_match.get("content", ""))
        return ""

    def listen(self) -> str:
        with sr.Microphone() as source:  # pragma: no cover - mikrofon bağımlı
            print("🎤 Dinliyorum...")
            self.recognizer.adjust_for_ambient_noise(source, duration=1)
            try:
                audio = self.recognizer.listen(
                    source,
                    timeout=self.config.LISTEN_TIMEOUT,
                    phrase_time_limit=self.config.PHRASE_LIMIT,
                )
                text = self.recognizer.recognize_google(audio, language="tr-TR")
                print(f"📝 Algılanan: {text}")
                return text
            except sr.WaitTimeoutError:
                print("⏱️  Konuşma algılanmadı.")
            except sr.UnknownValueError:
                print("🔇  Anlaşılamadı. Lütfen daha net konuşun.")
            except Exception as error:
                print(f"❌  Ses tanıma hatası: {error}")
        return ""

    def _format_ai_prompt(self, question: str) -> str:
        system_instruction = self.config.SYSTEM_PROMPT
        return f"{system_instruction}\nSoru: {question}\nYanıt:"  # kısa ve doğrudan

    def get_ai_response(self, question: str) -> str:
        if not self.model:
            return ""
        prompt = self._format_ai_prompt(question)
        try:
            response = self.model.generate_content(prompt)
            answer = (response.text or "").strip()
            if not answer:
                return ""
            sentences = [sentence.strip() for sentence in re.split(r"(?<=[.!?])\s+", answer)]
            trimmed = " ".join(sentences[: self.config.MAX_RESPONSE_SENTENCES])
            return trimmed or ""
        except Exception as error:
            print(f"⚠️  AI yanıtı alınamadı: {error}")
            return ""

    def get_response(self, question: str) -> str:
        kb_answer = self.retrieve_from_kb(question)
        if kb_answer:
            return kb_answer

        ai_answer = self.get_ai_response(question)
        if ai_answer:
            return ai_answer

        return "Bu konuda daha fazla bilgiye ihtiyacım var ama yardımcı olmaya hazırım."

    def speak(self, text: str) -> None:
        if not text:
            return
        try:
            tts = gTTS(text=text, lang=self.config.LANGUAGE, slow=False)
            with tempfile.NamedTemporaryFile(delete=False, suffix=".mp3") as temp_audio:
                tts.save(temp_audio.name)
            if not self.audio_initialized:
                self.audio_initialized = self._init_audio_output()
            if self.audio_initialized:
                pygame.mixer.music.load(tempfile.NamedTemporaryFile)
                pygame.mixer.music.load(temp_audio.name)
                pygame.mixer.music.play()
                while pygame.mixer.music.get_busy():  # pragma: no cover - donanım bağımlı
                    pygame.time.wait(150)
            os.unlink(temp_audio.name)
        except Exception as error:  # pragma: no cover - donanım bağımlı
            print(f"🔊  Seslendirme başarısız: {error}")

    def run(self) -> None:
        print("\n🤖 Sesli Asistan Hazır")
        print("Çıkış komutları: " + ", ".join(self.config.EXIT_COMMANDS))

        while True:
            user_text = self.listen().strip()
            if not user_text:
                continue

            lower = user_text.lower()
            if any(command in lower for command in self.config.EXIT_COMMANDS):
                print("👋  Görüşmek üzere!")
                break

            response = self.get_response(user_text)
            print(f"🤖 Asistan: {response}")
            self.speak(response)

    def shutdown(self) -> None:
        if pygame.mixer.get_init():
            pygame.mixer.music.stop()
            pygame.mixer.quit()

    def __del__(self) -> None:
        try:
            self.shutdown()
        except Exception:
            pass


def main() -> None:
    try:
        assistant = VoiceAssistant()
        assistant.run()
    except KeyboardInterrupt:
        print("\n👋  Program sonlandırıldı.")
    except Exception as error:
        print(f"❌  Sistem hatası: {error}")


if __name__ == "__main__":
    main()
