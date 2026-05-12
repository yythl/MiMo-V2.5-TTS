import os
import base64
import json
import uuid
import requests
from pathlib import Path
from src.config import Config

class MiMoClient:
    def __init__(self, api_key=None):
        self.api_key = api_key or Config.API_KEY
        self.base_url = Config.BASE_URL

    def _make_request(self, model, messages, audio_config):
        url = f"{self.base_url}/chat/completions"
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        data = {
            "model": model,
            "messages": messages,
            "audio": audio_config
        }

        print(f"模型: {model}")
        print(f"消息数量: {len(messages)}")
        print(f"音频配置: {list(audio_config.keys())}")

        response = requests.post(url, headers=headers, json=data, timeout=60)
        if response.status_code != 200:
            print(f"请求失败: {response.status_code}")
            print(f"响应: {response.text}")
        response.raise_for_status()
        return response.json()

    def text_to_speech(self, text, voice=None, format="wav", style_instruction=None, stream=False):
        messages = []

        if style_instruction:
            messages.append({
                "role": "user",
                "content": style_instruction
            })

        messages.append({
            "role": "assistant",
            "content": text
        })

        audio_config = {"format": format}
        if voice:
            audio_config["voice"] = voice

        if stream:
            data = self._make_request(Config.DEFAULT_MODEL, messages, audio_config)
            return self._create_stream_response(data)
        else:
            return self._create_response(self._make_request(Config.DEFAULT_MODEL, messages, audio_config))

    def voice_design_tts(self, voice_description, text, format="wav", stream=False):
        messages = [
            {
                "role": "user",
                "content": voice_description
            },
            {
                "role": "assistant",
                "content": text
            }
        ]

        audio_config = {"format": format}

        if stream:
            data = self._make_request(Config.VOICE_DESIGN_MODEL, messages, audio_config)
            return self._create_stream_response(data)
        else:
            return self._create_response(self._make_request(Config.VOICE_DESIGN_MODEL, messages, audio_config))

    def voice_clone_tts(self, audio_file_path, text, format="wav", stream=False):
        import mimetypes
        
        with open(audio_file_path, "rb") as audio_file:
            audio_data = base64.b64encode(audio_file.read()).decode("utf-8")

        # 获取文件的 MIME 类型
        mime_type, _ = mimetypes.guess_type(audio_file_path)
        if mime_type is None:
            if audio_file_path.endswith(".wav"):
                mime_type = "audio/wav"
            elif audio_file_path.endswith(".mp3"):
                mime_type = "audio/mpeg"
            elif audio_file_path.endswith(".m4a"):
                mime_type = "audio/mp4"
            else:
                mime_type = "audio/wav"
        
        # 构建 DataURL
        data_url = f"data:{mime_type};base64,{audio_data}"

        messages = [
            {
                "role": "assistant",
                "content": text
            }
        ]

        audio_config = {
            "format": format,
            "voice": data_url
        }

        if stream:
            data = self._make_request(Config.VOICE_CLONE_MODEL, messages, audio_config)
            return self._create_stream_response(data)
        else:
            return self._create_response(self._make_request(Config.VOICE_CLONE_MODEL, messages, audio_config))

    def _create_response(self, data):
        class Response:
            def __init__(self, data):
                self.data = data
                self.choices = [Choice(data)]

        class Choice:
            def __init__(self, data):
                self.message = Message(data["choices"][0]["message"])

        class Message:
            def __init__(self, message_data):
                self.audio = Audio(message_data["audio"])

        class Audio:
            def __init__(self, audio_data):
                self.data = audio_data.get("data", "")

        return Response(data)

    def _create_stream_response(self, data):
        class StreamResponse:
            def __init__(self, data):
                self.data = data

            def __iter__(self):
                return iter([])

        return StreamResponse(data)

    def generate_audio_file(self, text, voice=None, format="wav", style_instruction=None, output_dir="static/outputs"):
        os.makedirs(output_dir, exist_ok=True)

        if format == "pcm16":
            output_file = os.path.join(output_dir, f"{uuid.uuid4()}.wav")
        else:
            output_file = os.path.join(output_dir, f"{uuid.uuid4()}.{format}")

        if voice and voice in Config.PRESET_VOICES:
            response = self.text_to_speech(text, voice, format, style_instruction)
            audio_data = base64.b64decode(response.choices[0].message.audio.data)
            with open(output_file, "wb") as f:
                f.write(audio_data)
        else:
            response = self.voice_clone_tts(voice, text, format)
            audio_data = base64.b64decode(response.choices[0].message.audio.data)
            with open(output_file, "wb") as f:
                f.write(audio_data)

        return output_file

    def generate_streaming_audio(self, text, voice=None, format="pcm16", style_instruction=None):
        if voice and voice in Config.PRESET_VOICES:
            return self.text_to_speech(text, voice, format, style_instruction, stream=True)
        else:
            return self.voice_clone_tts(voice, text, format, stream=True)
