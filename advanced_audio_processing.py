"""
Gelişmiş Ses İşleme Modülü - Kalabalık Ortamlarda Konuşmacı Ayrımı
Bu modül çoklu konuşmacı ortamlarında hedef konuşmacıyı ayırt etmek için çeşitli teknikler kullanır.
"""

import numpy as np
import pyaudio
import speech_recognition as sr
from scipy import signal
from scipy.spatial.distance import cosine
import librosa
# import webrtcvad  # Windows'ta derleme sorunu nedeniyle devre dışı
import collections
import threading
import time
from typing import List, Tuple, Optional
import warnings

warnings.filterwarnings("ignore")


class BeamformingMicrophone:
    """Yönlü mikrofon simülasyonu - çoklu mikrofon dizisi gerektirir"""
    
    def __init__(self, num_mics=4, sample_rate=16000):
        self.num_mics = num_mics
        self.sample_rate = sample_rate
        self.mic_positions = self._create_circular_array()
        
    def _create_circular_array(self):
        """Dairesel mikrofon dizisi konumları"""
        positions = []
        for i in range(self.num_mics):
            angle = 2 * np.pi * i / self.num_mics
            x = 0.05 * np.cos(angle)  # 5cm yarıçap
            y = 0.05 * np.sin(angle)
            positions.append((x, y))
        return positions
    
    def apply_beamforming(self, audio_channels: List[np.ndarray], target_angle: float = 0) -> np.ndarray:
        """
        Belirli bir açıya odaklanan beamforming uygular
        target_angle: hedef açı (radyan cinsinden)
        """
        if len(audio_channels) != self.num_mics:
            raise ValueError(f"Expected {self.num_mics} audio channels, got {len(audio_channels)}")
        
        # Basit delay-and-sum beamforming
        sound_speed = 343  # m/s
        delays = []
        
        for pos in self.mic_positions:
            # Hedef açıdan gelen sesin her mikrofona ulaşma gecikmesi
            distance_diff = pos[0] * np.cos(target_angle) + pos[1] * np.sin(target_angle)
            delay_samples = int(distance_diff * self.sample_rate / sound_speed)
            delays.append(delay_samples)
        
        # Gecikmeleri kompanse et ve topla
        max_delay = max(delays)
        output = np.zeros(len(audio_channels[0]) + max_delay)
        
        for i, (channel, delay) in enumerate(zip(audio_channels, delays)):
            start_idx = max_delay - delay
            output[start_idx:start_idx + len(channel)] += channel
        
        return output[:len(audio_channels[0])]


class VoiceActivityDetector:
    """Ses aktivitesi tespiti - konuşma olmayan sesleri filtreler"""
    
    def __init__(self, sample_rate=16000, frame_duration=30):
        self.sample_rate = sample_rate
        self.frame_duration = frame_duration
        self.frame_length = int(sample_rate * frame_duration / 1000)
        # self.vad = webrtcvad.Vad(2)  # Windows'ta derleme sorunu nedeniyle devre dışı
        
    def is_speech(self, audio_data: np.ndarray) -> bool:
        """Ses verisi konuşma içeriyor mu kontrol eder - Basit enerji tabanlı tespit"""
        # Basit enerji tabanlı VAD (webrtcvad alternatifi)
        
        # RMS (Root Mean Square) enerji hesapla
        rms_energy = np.sqrt(np.mean(audio_data ** 2))
        
        # Zero crossing rate hesapla
        zero_crossings = np.sum(np.diff(np.signbit(audio_data)))
        zero_crossing_rate = zero_crossings / len(audio_data)
        
        # Eşik değerleri (demo için daha esnek)
        energy_threshold = 0.001  # Daha düşük enerji eşiği
        zcr_min = 0.001  # Daha düşük minimum ZCR
        zcr_max = 0.3  # Daha yüksek maksimum ZCR
        
        # Konuşma tespiti: yeterli enerji VEYA uygun ZCR (daha esnek)
        is_speech = (rms_energy > energy_threshold or 
                    (zcr_min < zero_crossing_rate < zcr_max and rms_energy > 0.0001))
        
        return is_speech


class SpeakerEmbedding:
    """Konuşmacı tanıma için ses özelliklerini çıkarır"""
    
    def __init__(self, sample_rate=16000):
        self.sample_rate = sample_rate
        
    def extract_mfcc_features(self, audio_data: np.ndarray) -> np.ndarray:
        """MFCC özelliklerini çıkarır"""
        # Librosa MFCC çıkarımı
        mfccs = librosa.feature.mfcc(
            y=audio_data, 
            sr=self.sample_rate, 
            n_mfcc=13,
            n_fft=2048,
            hop_length=512
        )
        return np.mean(mfccs.T, axis=0)  # Ortalama al
    
    def extract_spectral_features(self, audio_data: np.ndarray) -> np.ndarray:
        """Spektral özellikler çıkarır"""
        # Spektral özellikler
        spectral_centroids = librosa.feature.spectral_centroid(y=audio_data, sr=self.sample_rate)[0]
        spectral_rolloff = librosa.feature.spectral_rolloff(y=audio_data, sr=self.sample_rate)[0]
        spectral_bandwidth = librosa.feature.spectral_bandwidth(y=audio_data, sr=self.sample_rate)[0]
        
        # Zero crossing rate
        zcr = librosa.feature.zero_crossing_rate(audio_data)[0]
        
        features = np.concatenate([
            [np.mean(spectral_centroids), np.std(spectral_centroids)],
            [np.mean(spectral_rolloff), np.std(spectral_rolloff)],
            [np.mean(spectral_bandwidth), np.std(spectral_bandwidth)],
            [np.mean(zcr), np.std(zcr)]
        ])
        
        return features
    
    def get_speaker_embedding(self, audio_data: np.ndarray) -> np.ndarray:
        """Konuşmacı için birleşik embedding çıkarır"""
        mfcc_features = self.extract_mfcc_features(audio_data)
        spectral_features = self.extract_spectral_features(audio_data)
        return np.concatenate([mfcc_features, spectral_features])


class NoiseReduction:
    """Gürültü azaltma teknikleri"""
    
    @staticmethod
    def spectral_subtraction(audio_data: np.ndarray, noise_factor: float = 2.0) -> np.ndarray:
        """Spektral çıkarma ile gürültü azaltma"""
        # FFT al
        fft = np.fft.fft(audio_data)
        magnitude = np.abs(fft)
        phase = np.angle(fft)
        
        # İlk %10'unu gürültü olarak kabul et
        noise_length = int(len(magnitude) * 0.1)
        noise_spectrum = np.mean(magnitude[:noise_length])
        
        # Gürültüyü çıkar
        clean_magnitude = magnitude - noise_factor * noise_spectrum
        clean_magnitude = np.maximum(clean_magnitude, 0.1 * magnitude)  # Minimum seviye
        
        # Temiz sinyali yeniden oluştur
        clean_fft = clean_magnitude * np.exp(1j * phase)
        return np.real(np.fft.ifft(clean_fft))
    
    @staticmethod
    def wiener_filter(audio_data: np.ndarray, noise_power: float = 0.01) -> np.ndarray:
        """Wiener filtresi ile gürültü azaltma"""
        # Basit Wiener filtresi implementasyonu
        signal_power = np.var(audio_data)
        wiener_gain = signal_power / (signal_power + noise_power)
        return audio_data * wiener_gain


class MultiSpeakerAudioProcessor:
    """Ana çoklu konuşmacı ses işleme sınıfı"""
    
    def __init__(self, sample_rate=16000):
        self.sample_rate = sample_rate
        self.beamformer = BeamformingMicrophone(sample_rate=sample_rate)
        self.vad = VoiceActivityDetector(sample_rate=sample_rate)
        self.speaker_embedding = SpeakerEmbedding(sample_rate=sample_rate)
        
        # Kayıtlı konuşmacı profilleri
        self.speaker_profiles = {}
        self.target_speaker_profile = None
        
        # Ses geçmişi
        self.audio_history = collections.deque(maxlen=10)
        
    def register_target_speaker(self, audio_sample: np.ndarray, speaker_name: str = "target"):
        """Hedef konuşmacıyı kaydet"""
        if self.vad.is_speech(audio_sample):
            embedding = self.speaker_embedding.get_speaker_embedding(audio_sample)
            self.speaker_profiles[speaker_name] = embedding
            self.target_speaker_profile = embedding
            print(f"✅ Konuşmacı '{speaker_name}' kaydedildi!")
            return True
        else:
            print("❌ Konuşma tespit edilemedi. Lütfen net bir şekilde konuşun.")
            return False
    
    def identify_speaker(self, audio_sample: np.ndarray) -> Tuple[Optional[str], float]:
        """Konuşmacıyı tanımla"""
        if not self.speaker_profiles:
            return None, 0.0
        
        current_embedding = self.speaker_embedding.get_speaker_embedding(audio_sample)
        
        best_match = None
        best_similarity = 0.0
        
        for speaker_name, profile in self.speaker_profiles.items():
            # Cosine similarity kullan
            similarity = 1 - cosine(current_embedding, profile)
            if similarity > best_similarity:
                best_similarity = similarity
                best_match = speaker_name
        
        return best_match, best_similarity
    
    def process_audio(self, audio_data: np.ndarray, 
                     apply_noise_reduction: bool = True,
                     similarity_threshold: float = 0.7) -> Tuple[np.ndarray, bool, float]:
        """
        Ses verisini işle ve hedef konuşmacıya ait olup olmadığını kontrol et
        
        Returns:
            processed_audio: İşlenmiş ses verisi
            is_target_speaker: Hedef konuşmacı mı?
            confidence: Güven skoru
        """
        
        # Gürültü azaltma
        if apply_noise_reduction:
            audio_data = NoiseReduction.spectral_subtraction(audio_data)
        
        # Konuşma aktivitesi kontrolü
        if not self.vad.is_speech(audio_data):
            return audio_data, False, 0.0
        
        # Konuşmacı tanıma
        if self.target_speaker_profile is not None:
            speaker_name, confidence = self.identify_speaker(audio_data)
            is_target = speaker_name == "target" and confidence > similarity_threshold
            return audio_data, is_target, confidence
        
        # Hedef konuşmacı kayıtlı değilse, tüm konuşmaları kabul et
        return audio_data, True, 1.0
    
    def adaptive_threshold_adjustment(self, recent_confidences: List[float]):
        """Ortam koşullarına göre eşik değerini ayarla"""
        if len(recent_confidences) >= 5:
            avg_confidence = np.mean(recent_confidences)
            if avg_confidence < 0.5:
                # Gürültülü ortam, eşiği düşür
                return 0.6
            elif avg_confidence > 0.8:
                # Temiz ortam, eşiği yükselt
                return 0.75
        return 0.7  # Varsayılan eşik


# Test ve örnek kullanım
if __name__ == "__main__":
    processor = MultiSpeakerAudioProcessor()
    
    print("🎤 Çoklu Konuşmacı Ses İşleme Sistemi")
    print("1. Önce hedef konuşmacıyı kaydetmeniz gerekiyor")
    print("2. Sistem sadece o konuşmacının sesini algılayacak")
    
    # Burada gerçek ses kaydı ve işleme kodu olacak
    # Örnek kullanım için simüle edilmiş veri
    sample_audio = np.random.randn(16000)  # 1 saniye ses
    
    # Hedef konuşmacıyı kaydet
    processor.register_target_speaker(sample_audio, "ana_kullanici")
    
    # Ses işleme testi
    processed, is_target, confidence = processor.process_audio(sample_audio)
    print(f"Hedef konuşmacı: {is_target}, Güven: {confidence:.2f}")
