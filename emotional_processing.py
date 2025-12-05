"""
Duygusal İşleme Modülü - Sesli Asistan için Duygu Tanıma ve İşleme
Bu modül kullanıcının sesindeki duyguları analiz eder ve uygun duygusal yanıtlar üretir.
"""

import numpy as np
import librosa
from scipy import stats
from typing import Dict, List, Tuple, Optional
import re
import json
from dataclasses import dataclass
from datetime import datetime, timedelta
from collections import deque
import logging

logger = logging.getLogger(__name__)


@dataclass
class EmotionalState:
    """Duygusal durum veri yapısı"""
    emotion: str
    intensity: float  # 0.0 - 1.0
    confidence: float  # 0.0 - 1.0
    timestamp: datetime
    context: str = ""


class VoiceEmotionAnalyzer:
    """Ses verisi üzerinden duygu analizi yapan sınıf"""
    
    def __init__(self, sample_rate=16000):
        self.sample_rate = sample_rate
        
        # Duygu kategorileri ve özellikleri
        self.emotion_features = {
            'mutlu': {
                'pitch_range': (200, 400),  # Hz
                'energy_threshold': 0.6,
                'zero_crossing_rate': (0.1, 0.3),
                'spectral_centroid': (1500, 3000)
            },
            'üzgün': {
                'pitch_range': (80, 180),
                'energy_threshold': 0.3,
                'zero_crossing_rate': (0.05, 0.15),
                'spectral_centroid': (800, 1500)
            },
            'kızgın': {
                'pitch_range': (150, 350),
                'energy_threshold': 0.8,
                'zero_crossing_rate': (0.2, 0.4),
                'spectral_centroid': (2000, 4000)
            },
            'sakin': {
                'pitch_range': (100, 200),
                'energy_threshold': 0.4,
                'zero_crossing_rate': (0.08, 0.2),
                'spectral_centroid': (1000, 2000)
            },
            'heyecanlı': {
                'pitch_range': (180, 380),
                'energy_threshold': 0.7,
                'zero_crossing_rate': (0.15, 0.35),
                'spectral_centroid': (1800, 3500)
            },
            'yorgun': {
                'pitch_range': (70, 160),
                'energy_threshold': 0.2,
                'zero_crossing_rate': (0.03, 0.12),
                'spectral_centroid': (600, 1200)
            }
        }
    
    def extract_prosodic_features(self, audio_data: np.ndarray) -> Dict[str, float]:
        """Sesden prozodik özellikleri çıkar"""
        features = {}
        
        try:
            # Pitch (temel frekans) hesaplama
            pitches, magnitudes = librosa.piptrack(
                y=audio_data, 
                sr=self.sample_rate,
                threshold=0.1
            )
            
            # En güçlü pitch değerlerini al
            pitch_values = []
            for t in range(pitches.shape[1]):
                index = magnitudes[:, t].argmax()
                pitch = pitches[index, t]
                if pitch > 0:
                    pitch_values.append(pitch)
            
            if pitch_values:
                features['pitch_mean'] = np.mean(pitch_values)
                features['pitch_std'] = np.std(pitch_values)
                features['pitch_min'] = np.min(pitch_values)
                features['pitch_max'] = np.max(pitch_values)
            else:
                features['pitch_mean'] = 0
                features['pitch_std'] = 0
                features['pitch_min'] = 0
                features['pitch_max'] = 0
            
            # Enerji özellikleri
            rms_energy = librosa.feature.rms(y=audio_data)[0]
            features['energy_mean'] = np.mean(rms_energy)
            features['energy_std'] = np.std(rms_energy)
            
            # Zero crossing rate
            zcr = librosa.feature.zero_crossing_rate(audio_data)[0]
            features['zcr_mean'] = np.mean(zcr)
            
            # Spektral özellikler
            spectral_centroids = librosa.feature.spectral_centroid(y=audio_data, sr=self.sample_rate)[0]
            features['spectral_centroid_mean'] = np.mean(spectral_centroids)
            
            # Tempo ve ritim
            tempo, _ = librosa.beat.beat_track(y=audio_data, sr=self.sample_rate)
            features['tempo'] = tempo
            
            # Konuşma hızı (yaklaşık)
            onset_frames = librosa.onset.onset_detect(y=audio_data, sr=self.sample_rate)
            features['speech_rate'] = len(onset_frames) / (len(audio_data) / self.sample_rate)
            
        except Exception as e:
            logger.warning(f"Özellik çıkarma hatası: {e}")
            # Varsayılan değerler
            for key in ['pitch_mean', 'pitch_std', 'energy_mean', 'zcr_mean', 'spectral_centroid_mean', 'tempo', 'speech_rate']:
                features[key] = 0.0
        
        return features
    
    def classify_emotion(self, features: Dict[str, float]) -> Tuple[str, float]:
        """Özelliklere göre duygu sınıflandırması"""
        emotion_scores = {}
        
        for emotion, thresholds in self.emotion_features.items():
            score = 0.0
            total_criteria = 0
            
            # Pitch kontrolü
            if features['pitch_mean'] > 0:
                pitch_min, pitch_max = thresholds['pitch_range']
                if pitch_min <= features['pitch_mean'] <= pitch_max:
                    score += 1.0
                total_criteria += 1
            
            # Enerji kontrolü
            if features['energy_mean'] >= thresholds['energy_threshold'] * 0.8:
                score += 1.0
            total_criteria += 1
            
            # ZCR kontrolü
            zcr_min, zcr_max = thresholds['zero_crossing_rate']
            if zcr_min <= features['zcr_mean'] <= zcr_max:
                score += 1.0
            total_criteria += 1
            
            # Spektral centroid kontrolü
            sc_min, sc_max = thresholds['spectral_centroid']
            if sc_min <= features['spectral_centroid_mean'] <= sc_max:
                score += 1.0
            total_criteria += 1
            
            # Konuşma hızı bonusu
            if emotion == 'heyecanlı' and features['speech_rate'] > 3:
                score += 0.5
            elif emotion == 'sakin' and features['speech_rate'] < 2:
                score += 0.5
            
            emotion_scores[emotion] = score / total_criteria if total_criteria > 0 else 0
        
        # En yüksek skoru al
        best_emotion = max(emotion_scores, key=emotion_scores.get)
        confidence = emotion_scores[best_emotion]
        
        return best_emotion, confidence
    
    def analyze_emotion(self, audio_data: np.ndarray, context: str = "") -> EmotionalState:
        """Ana duygu analizi fonksiyonu"""
        features = self.extract_prosodic_features(audio_data)
        emotion, confidence = self.classify_emotion(features)
        
        # Yoğunluk hesaplama (enerji ve pitch değişkenliğine göre)
        intensity = min(1.0, (features['energy_mean'] + features['pitch_std'] / 100) * 0.5)
        
        return EmotionalState(
            emotion=emotion,
            intensity=intensity,
            confidence=confidence,
            timestamp=datetime.now(),
            context=context
        )


class TextEmotionAnalyzer:
    """Metin içeriğinden duygu analizi"""
    
    def __init__(self):
        # Türkçe duygu kelimeleri sözlüğü
        self.emotion_keywords = {
            'mutlu': [
                'mutlu', 'sevinçli', 'keyifli', 'güzel', 'harika', 'muhteşem', 
                'süper', 'mükemmel', 'başarılı', 'gülerek', 'gülümseyerek',
                'neşeli', 'coşkulu', 'heyecanlı', 'pozitif', 'iyi', 'güzel'
            ],
            'üzgün': [
                'üzgün', 'mutsuz', 'kötü', 'berbat', 'acı', 'ağlayarak',
                'hüzünlü', 'melankolik', 'depresif', 'kederli', 'karamsar',
                'mahzun', 'perişan', 'yıkık', 'morale', 'bunalım'
            ],
            'kızgın': [
                'kızgın', 'sinirli', 'öfkeli', 'hiddetli', 'bıkkın', 'şaşkın',
                'rahatsız', 'gergin', 'agresif', 'huysuz', 'kavgacı',
                'delirmiş', 'çılgın', 'asabi', 'tahammülsüz'
            ],
            'korku': [
                'korkmuş', 'korkak', 'ürkmüş', 'tedirgin', 'endişeli',
                'panik', 'kaygılı', 'gergin', 'stresli', 'dehşet'
            ],
            'şaşkın': [
                'şaşırmış', 'hayret', 'inanamam', 'vay', 'oha', 'şok',
                'inanılmaz', 'nasıl olur', 'gerçek mi', 'ciddi misin'
            ],
            'sakin': [
                'sakin', 'huzurlu', 'rahat', 'dingin', 'serinkanlı',
                'stabil', 'dengeli', 'ölçülü', 'soğukkanlı'
            ]
        }
        
        # Yoğunluk artırıcı kelimeler
        self.intensity_modifiers = {
            'çok': 1.5, 'aşırı': 1.8, 'son derece': 2.0, 'fevkalade': 1.7,
            'oldukça': 1.3, 'gayet': 1.2, 'bayağı': 1.4, 'epey': 1.3,
            'biraz': 0.7, 'hafif': 0.6, 'az': 0.5, 'ufak': 0.6
        }
    
    def analyze_text_emotion(self, text: str) -> Tuple[str, float, float]:
        """Metinden duygu analizi"""
        text_lower = text.lower()
        emotion_scores = {emotion: 0 for emotion in self.emotion_keywords}
        
        # Duygu kelimelerini say
        for emotion, keywords in self.emotion_keywords.items():
            for keyword in keywords:
                if keyword in text_lower:
                    emotion_scores[emotion] += 1
        
        if not any(emotion_scores.values()):
            return 'nötr', 0.5, 0.3
        
        # En güçlü duyguyu bul
        dominant_emotion = max(emotion_scores, key=emotion_scores.get)
        
        # Yoğunluk hesaplama
        intensity = min(1.0, emotion_scores[dominant_emotion] * 0.3)
        
        # Yoğunluk modifiye edicilerini kontrol et
        for modifier, multiplier in self.intensity_modifiers.items():
            if modifier in text_lower:
                intensity *= multiplier
                break
        
        intensity = min(1.0, intensity)
        confidence = emotion_scores[dominant_emotion] / 3  # Normalize et
        
        return dominant_emotion, intensity, min(1.0, confidence)


class EmotionalMemory:
    """Duygusal hafıza ve bağlam yönetimi"""
    
    def __init__(self, max_history=20):
        self.emotion_history = deque(maxlen=max_history)
        self.current_mood = 'nötr'
        self.mood_stability = 0.0  # 0-1, ne kadar stabil
        self.user_emotional_profile = {
            'dominant_emotions': {},
            'average_intensity': 0.0,
            'emotional_volatility': 0.0  # Ne kadar değişken
        }
    
    def add_emotional_state(self, state: EmotionalState):
        """Yeni duygusal durum ekle"""
        self.emotion_history.append(state)
        self._update_current_mood()
        self._update_user_profile()
    
    def _update_current_mood(self):
        """Mevcut ruh halini güncelle"""
        if len(self.emotion_history) < 3:
            return
        
        # Son 5 duygu durumunu al
        recent_emotions = list(self.emotion_history)[-5:]
        
        # Ağırlıklı ortalama (son olanlar daha önemli)
        weights = np.exp(np.linspace(0, 1, len(recent_emotions)))
        emotion_counts = {}
        
        for i, state in enumerate(recent_emotions):
            weight = weights[i] * state.confidence * state.intensity
            emotion_counts[state.emotion] = emotion_counts.get(state.emotion, 0) + weight
        
        if emotion_counts:
            self.current_mood = max(emotion_counts, key=emotion_counts.get)
            
            # Stabilite hesaplama
            recent_emotions_only = [s.emotion for s in recent_emotions]
            unique_emotions = len(set(recent_emotions_only))
            self.mood_stability = 1.0 - (unique_emotions / len(recent_emotions_only))
    
    def _update_user_profile(self):
        """Kullanıcı duygusal profilini güncelle"""
        if not self.emotion_history:
            return
        
        # Baskın duyguları say
        emotion_counts = {}
        total_intensity = 0
        
        for state in self.emotion_history:
            emotion_counts[state.emotion] = emotion_counts.get(state.emotion, 0) + 1
            total_intensity += state.intensity
        
        # Profili güncelle
        total_states = len(self.emotion_history)
        self.user_emotional_profile['dominant_emotions'] = {
            emotion: count/total_states for emotion, count in emotion_counts.items()
        }
        self.user_emotional_profile['average_intensity'] = total_intensity / total_states
        
        # Değişkenlik hesaplama
        if len(self.emotion_history) > 5:
            recent_intensities = [s.intensity for s in list(self.emotion_history)[-10:]]
            self.user_emotional_profile['emotional_volatility'] = np.std(recent_intensities)
    
    def get_emotional_context(self) -> str:
        """Duygusal bağlam metni döndür"""
        if not self.emotion_history:
            return "Kullanıcı henüz duygusal veri yok."
        
        context_parts = []
        context_parts.append(f"Mevcut ruh hali: {self.current_mood}")
        context_parts.append(f"Duygusal stabilite: {'yüksek' if self.mood_stability > 0.7 else 'orta' if self.mood_stability > 0.4 else 'düşük'}")
        
        # Son duygusal durumu
        last_state = self.emotion_history[-1]
        context_parts.append(f"Son duygusal durum: {last_state.emotion} (yoğunluk: {last_state.intensity:.1f})")
        
        return " | ".join(context_parts)
    
    def suggest_response_tone(self) -> Dict[str, str]:
        """Önerilen yanıt tonu"""
        tone_mapping = {
            'mutlu': {'tone': 'neşeli', 'style': 'Enerjik ve olumlu bir dil kullan'},
            'üzgün': {'tone': 'empatik', 'style': 'Anlayışlı ve destekleyici ol'},
            'kızgın': {'tone': 'sakinleştirici', 'style': 'Sakin ve yapıcı bir yaklaşım benimse'},
            'korku': {'tone': 'güven verici', 'style': 'Rahatlatıcı ve cesaretlendirici ol'},
            'şaşkın': {'tone': 'açıklayıcı', 'style': 'Net ve anlaşılır açıklamalar ver'},
            'sakin': {'tone': 'dengeli', 'style': 'Doğal ve rahat bir konuşma tarzı'},
            'heyecanlı': {'tone': 'coşkulu', 'style': 'Enerjisini paylaş ve destekle'},
            'yorgun': {'tone': 'destekleyici', 'style': 'Anlayışlı ve motive edici ol'}
        }
        
        return tone_mapping.get(self.current_mood, {
            'tone': 'doğal', 
            'style': 'Samimi ve yardımcı bir yaklaşım benimse'
        })


class EmotionalResponseGenerator:
    """Duygusal duruma göre yanıt üreten sınıf"""
    
    def __init__(self):
        # Duygusal yanıt şablonları
        self.emotional_responses = {
            'mutlu': {
                'acknowledgments': [
                    "Ne kadar güzel! 😊", "Harika haber! 🎉", "Bu çok sevindirici! ✨",
                    "Mutluluğun bana da geçti! 😄", "Bunun için gerçekten mutluyum! 🌟"
                ],
                'transitions': [
                    "Bu güzel haberden sonra,", "Bu pozitif enerjiyle,", 
                    "Bu güzel ruh halinle,", "Bu sevinçle birlikte,"
                ]
            },
            'üzgün': {
                'acknowledgments': [
                    "Seni anlıyorum... 💙", "Bu gerçekten zor olmalı.", "Üzülmen doğal.",
                    "Yanındayım.", "Bu durumu anlayabiliyorum."
                ],
                'transitions': [
                    "Belki şu da yardımcı olabilir:", "Bu konuda şunu söyleyebilirim:",
                    "Umuyorum ki bu bilgi faydalı olur:", "Sana şunu önerebilirim:"
                ]
            },
            'kızgın': {
                'acknowledgments': [
                    "Sinirlenmen anlaşılabilir.", "Bu duruma kızman normal.",
                    "Haklı bir tepki bu.", "Anlıyorum, bu sinir bozucu."
                ],
                'transitions': [
                    "Belki şu yaklaşım işe yarayabilir:", "Sakinleşmen için şunu öneririm:",
                    "Bu konuda objektif olarak bakarsak:", "Yapıcı bir çözüm için:"
                ]
            },
            'korku': {
                'acknowledgments': [
                    "Endişelenmek normal.", "Bu kaygın anlaşılabilir.",
                    "Korkman doğal bir tepki.", "Güvende olduğunu bil."
                ],
                'transitions': [
                    "Seni rahatlatmak için:", "Bu konuda şunu bil:",
                    "Güven vermen için:", "Endişeni gidermek adına:"
                ]
            },
            'heyecanlı': {
                'acknowledgments': [
                    "Bu heyecan müthiş! 🚀", "Enerjin harika! ⚡", 
                    "Bu coşku bulaşıcı! 🔥", "Heyecanını hissediyorum! 🌟"
                ],
                'transitions': [
                    "Bu heyecanla birlikte,", "Bu enerjiyle,",
                    "Bu coşkuyu sürdürerek,", "Bu motivasyonla,"
                ]
            }
        }
    
    def generate_emotional_response_prefix(self, emotion: str, intensity: float) -> str:
        """Duygusal duruma göre yanıt ön eki oluştur"""
        if emotion not in self.emotional_responses:
            return ""
        
        responses = self.emotional_responses[emotion]
        
        # Yoğunluğa göre yanıt seç
        acknowledgments = responses['acknowledgments']
        if intensity > 0.7:
            # Yüksek yoğunluk - daha güçlü ifadeler
            selected = acknowledgments[0] if acknowledgments else ""
        elif intensity > 0.4:
            # Orta yoğunluk - dengeli ifadeler
            selected = acknowledgments[len(acknowledgments)//2] if acknowledgments else ""
        else:
            # Düşük yoğunluk - hafif ifadeler
            selected = acknowledgments[-1] if acknowledgments else ""
        
        return selected
    
    def generate_emotional_transition(self, emotion: str) -> str:
        """Duygusal geçiş ifadesi oluştur"""
        if emotion not in self.emotional_responses:
            return "Bu konuda"
        
        transitions = self.emotional_responses[emotion]['transitions']
        return transitions[0] if transitions else "Bu konuda"
    
    def adapt_response_style(self, base_response: str, emotion: str, intensity: float) -> str:
        """Temel yanıtı duygusal duruma göre uyarla"""
        # Duygusal ön ek ekle
        prefix = self.generate_emotional_response_prefix(emotion, intensity)
        transition = self.generate_emotional_transition(emotion)
        
        if prefix:
            return f"{prefix} {transition} {base_response}"
        else:
            return base_response


# Test ve örnek kullanım
if __name__ == "__main__":
    # Ses duygu analizi testi
    voice_analyzer = VoiceEmotionAnalyzer()
    text_analyzer = TextEmotionAnalyzer()
    memory = EmotionalMemory()
    response_gen = EmotionalResponseGenerator()
    
    print("🎭 Duygusal İşleme Sistemi Test Modu")
    
    # Metin duygu analizi testi
    test_texts = [
        "Çok mutluyum bugün harika bir gün!",
        "Bu durum beni çok üzüyor, berbat hissediyorum.",
        "Bu kadar sinir bozucu bir şey olamaz!",
        "Biraz endişeliyim, acaba doğru mu yapıyorum?"
    ]
    
    for text in test_texts:
        emotion, intensity, confidence = text_analyzer.analyze_text_emotion(text)
        print(f"Metin: '{text}'")
        print(f"Duygu: {emotion}, Yoğunluk: {intensity:.2f}, Güven: {confidence:.2f}")
        
        # Yanıt önerisi
        adapted_response = response_gen.adapt_response_style(
            "Bu konuda sana yardımcı olabilirim.", emotion, intensity
        )
        print(f"Önerilen yanıt: {adapted_response}\n")
