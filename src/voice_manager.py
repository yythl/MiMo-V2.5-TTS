import os
import json
import uuid
from pathlib import Path
from datetime import datetime

class VoiceManager:
    def __init__(self, timbre_dir="Timbre"):
        self.timbre_dir = timbre_dir
        self.voices_file = os.path.join(timbre_dir, "voices.json")
        self._ensure_dir()
        self._ensure_voices_file()

    def _ensure_dir(self):
        os.makedirs(self.timbre_dir, exist_ok=True)

    def _ensure_voices_file(self):
        if not os.path.exists(self.voices_file):
            with open(self.voices_file, "w", encoding="utf-8") as f:
                json.dump({"voices": []}, f, ensure_ascii=False, indent=2)

    def _load_voices(self):
        with open(self.voices_file, "r", encoding="utf-8") as f:
            return json.load(f)

    def _save_voices(self, data):
        with open(self.voices_file, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    def add_voice(self, name, audio_path, reference_text, description=""):
        data = self._load_voices()

        voice_id = str(uuid.uuid4())[:8]

        audio_filename = f"{voice_id}_{os.path.basename(audio_path)}"
        audio_dest = os.path.join(self.timbre_dir, audio_filename)
        import shutil
        shutil.move(audio_path, audio_dest)

        voice_info = {
            "id": voice_id,
            "name": name,
            "audio_file": audio_filename,
            "reference_text": reference_text,
            "description": description,
            "created_at": datetime.now().isoformat(),
            "status": "ready"
        }

        data["voices"].append(voice_info)
        self._save_voices(data)

        return voice_info

    def get_voices(self):
        data = self._load_voices()
        return data.get("voices", [])

    def get_voice_by_id(self, voice_id):
        voices = self.get_voices()
        for voice in voices:
            if voice["id"] == voice_id:
                return voice
        return None

    def get_voice_by_name(self, name):
        voices = self.get_voices()
        for voice in voices:
            if voice["name"] == name:
                return voice
        return None

    def delete_voice(self, voice_id):
        data = self._load_voices()
        voice_to_delete = None

        for i, voice in enumerate(data["voices"]):
            if voice["id"] == voice_id:
                voice_to_delete = voice
                del data["voices"][i]
                break

        if voice_to_delete:
            audio_file = os.path.join(self.timbre_dir, voice_to_delete["audio_file"])
            if os.path.exists(audio_file):
                os.remove(audio_file)

            self._save_voices(data)
            return True

        return False

    def update_voice(self, voice_id, name=None, description=None):
        data = self._load_voices()

        for voice in data["voices"]:
            if voice["id"] == voice_id:
                if name:
                    voice["name"] = name
                if description is not None:
                    voice["description"] = description
                self._save_voices(data)
                return voice

        return None

    def get_audio_path(self, voice_id):
        voice = self.get_voice_by_id(voice_id)
        if voice:
            return os.path.join(self.timbre_dir, voice["audio_file"])
        return None
