import asyncio
import websockets
import json
from collections import deque

# Konfigürasyon
SAMPLE_RATE = 44100
BUFFER_SIZE = 1024

# Shape Key Profilleri (Blender'daki isimlerle eşleştirin)
PHONEME_PROFILES = {
    "A": {"jaw_open": 0.8, "mouth_wide": 0.6},
    "E": {"jaw_open": 0.4, "mouth_wide": 0.7},
    "I": {"jaw_open": 0.3, "mouth_narrow": 0.9},
    "O": {"jaw_open": 0.6, "mouth_round": 0.8},
    "U": {"jaw_open": 0.5, "mouth_pucker": 0.7}
}


class AudioAnalyzer:
    def __init__(self):
        self.audio_buffer = deque(maxlen=SAMPLE_RATE // BUFFER_SIZE)

    def analyze(self, volume):
        volume_clamped = min(max(volume, 0), 1)
        if volume_clamped > 0.7:
            return "A"
        elif volume_clamped > 0.5:
            return "O"
        elif volume_clamped > 0.3:
            return "E"
        else:
            return "I"


async def handle_client(websocket):
    analyzer = AudioAnalyzer()
    print("Unity Bağlandı")

    try:
        async for volume_data in websocket:
            try:
                # Virgüllü sayıları ve bilinmeyen formatları handle et
                volume = float(volume_data.replace(',', '.'))

                phoneme = analyzer.analyze(volume)
                response = {
                    "phoneme": phoneme,
                    "shapes": PHONEME_PROFILES.get(phoneme, {}),
                    "volume": volume
                }
                await websocket.send(json.dumps(response, ensure_ascii=False))

            except ValueError as e:
                print(f"Hatalı veri: '{volume_data}'. Hata: {str(e)}")
                await websocket.send(json.dumps({"error": "Geçersiz veri formatı"}))

    except websockets.exceptions.ConnectionClosedOK:
        print("Unity bağlantısı normal kapatıldı")
    except Exception as e:
        print(f"Beklenmeyen hata: {str(e)}")


async def main():
    print("WebSocket sunucusu başlatılıyor...")
    async with websockets.serve(
            handle_client,
            "localhost",
            8080,
            ping_interval=None,
            max_size=2 ** 20  # 1MB max mesaj boyutu
    ):
        print("Sunucu çalışıyor: ws://localhost:8080")
        await asyncio.Future()  # Sonsuza kadar çalış


if __name__ == "__main__":
    asyncio.run(main())