import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    API_KEY = os.getenv("MIMO_API_KEY", "your-api-key-here")
    BASE_URL = "https://api.xiaomimimo.com/v1"

    DEFAULT_MODEL = "mimo-v2.5-tts"
    VOICE_DESIGN_MODEL = "mimo-v2.5-tts-voicedesign"
    VOICE_CLONE_MODEL = "mimo-v2.5-tts-voiceclone"

    PRESET_VOICES = {
        "mimo_default": "MiMo-默认",
        "冰糖": "冰糖",
        "茉莉": "茉莉",
        "苏打": "苏打",
        "白桦": "白桦",
        "Mia": "Mia",
        "Chloe": "Chloe",
        "Milo": "Milo",
        "Dean": "Dean"
    }

    SUPPORTED_FORMATS = ["wav", "mp3", "pcm16"]

    @staticmethod
    def validate():
        if not Config.API_KEY or Config.API_KEY == "your-api-key-here":
            raise ValueError("MIMO_API_KEY 未设置或无效")
