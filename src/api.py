import os
import base64
import uuid
import json
import shutil
from pathlib import Path
from datetime import datetime
from fastapi import FastAPI, UploadFile, File, HTTPException, Form
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from src.client import MiMoClient
from src.voice_manager import VoiceManager
from src.config import Config
import numpy as np

app = FastAPI(title="MiMo-V2.5-TTS")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

client = None
voice_manager = VoiceManager()
api_keys_file = Path("api_keys.json")

def load_api_keys():
    if api_keys_file.exists():
        with open(api_keys_file, "r", encoding="utf-8") as f:
            return json.load(f)
    return []

def save_api_keys(keys):
    with open(api_keys_file, "w", encoding="utf-8") as f:
        json.dump(keys, f, ensure_ascii=False, indent=2)

def get_client():
    global client
    if client is None:
        try:
            Config.validate()
            client = MiMoClient()
        except ValueError as e:
            raise HTTPException(status_code=400, detail=str(e))
    return client

@app.get("/")
async def read_root():
    return FileResponse("static/index.html")

class TestRequest(BaseModel):
    api_key: str

class APIKeyRequest(BaseModel):
    key: str
    valid: bool = True

@app.get("/api/keys")
async def get_api_keys():
    try:
        keys = load_api_keys()
        return JSONResponse({"keys": keys})
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/keys")
async def save_api_key(request: APIKeyRequest):
    try:
        keys = load_api_keys()
        key_id = str(uuid.uuid4())[:8]
        key_info = {
            "id": key_id,
            "key": request.key,
            "valid": request.valid,
            "created_at": datetime.now().isoformat()
        }
        keys.append(key_info)
        save_api_keys(keys)
        return JSONResponse({"success": True, "id": key_id, "message": "API Key保存成功"})
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.delete("/api/keys/{key_id}")
async def delete_api_key(key_id: str):
    try:
        keys = load_api_keys()
        original_length = len(keys)
        keys = [k for k in keys if k.get("id") != key_id]
        if len(keys) == original_length:
            raise HTTPException(status_code=404, detail="未找到该API Key")
        save_api_keys(keys)
        return JSONResponse({"success": True, "message": "删除成功"})
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/test")
async def test_api_key(request: TestRequest):
    try:
        test_client = MiMoClient(api_key=request.api_key)
        test_client.text_to_speech("测试", "冰糖", "wav", None)
        return JSONResponse({"success": True, "message": "API Key测试通过"})
    except Exception as e:
        return JSONResponse({"success": False, "message": str(e)}, status_code=400)

class TTSRequest(BaseModel):
    text: str
    voice: str = None
    format: str = "wav"
    style: str = None
    api_key: str = None

def get_tts_client(api_key: str = None):
    if api_key:
        return MiMoClient(api_key=api_key)
    return get_client()

@app.post("/api/tts")
async def text_to_speech(request: TTSRequest):
    try:
        mimo_client = get_tts_client(request.api_key)

        os.makedirs("static/outputs", exist_ok=True)

        if request.format == "pcm16":
            output_file = os.path.join("static/outputs", f"{uuid.uuid4()}.wav")
        else:
            output_file = os.path.join("static/outputs", f"{uuid.uuid4()}.{request.format}")

        if request.voice and request.voice in Config.PRESET_VOICES:
            response = mimo_client.text_to_speech(request.text, request.voice, request.format, request.style)
            audio_data = base64.b64decode(response.choices[0].message.audio.data)
            with open(output_file, "wb") as f:
                f.write(audio_data)
        else:
            if request.voice and not request.voice.startswith("mimo_"):
                voice_info = voice_manager.get_voice_by_name(request.voice)
                if voice_info:
                    audio_path = voice_manager.get_audio_path(voice_info["id"])
                    if audio_path:
                        response = mimo_client.voice_clone_tts(audio_path, request.text, request.format)
                        audio_data = base64.b64decode(response.choices[0].message.audio.data)
                        with open(output_file, "wb") as f:
                            f.write(audio_data)
                    else:
                        raise HTTPException(status_code=400, detail="音色文件不存在")
                else:
                    raise HTTPException(status_code=400, detail="未找到该音色")
            else:
                response = mimo_client.text_to_speech(request.text, request.voice, request.format, request.style)
                audio_data = base64.b64decode(response.choices[0].message.audio.data)
                with open(output_file, "wb") as f:
                    f.write(audio_data)

        audio_url = f"/outputs/{os.path.basename(output_file)}"

        return JSONResponse({
            "success": True,
            "audio_url": audio_url,
            "format": request.format
        })

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"语音合成失败: {str(e)}")

class VoiceDesignRequest(BaseModel):
    voice_description: str
    text: str
    format: str = "wav"
    api_key: str = None

@app.post("/api/voice-design")
async def voice_design_tts(request: VoiceDesignRequest):
    try:
        mimo_client = get_tts_client(request.api_key)

        os.makedirs("static/outputs", exist_ok=True)

        if request.format == "pcm16":
            output_file = os.path.join("static/outputs", f"{uuid.uuid4()}.wav")
        else:
            output_file = os.path.join("static/outputs", f"{uuid.uuid4()}.{request.format}")

        response = mimo_client.voice_design_tts(request.voice_description, request.text, request.format)
        audio_data = base64.b64decode(response.choices[0].message.audio.data)

        with open(output_file, "wb") as f:
            f.write(audio_data)

        audio_url = f"/outputs/{os.path.basename(output_file)}"

        return JSONResponse({
            "success": True,
            "audio_url": audio_url,
            "format": request.format
        })

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"音色设计语音合成失败: {str(e)}")

@app.post("/api/upload-voice")
async def upload_voice(name: str = Form(...), reference_text: str = Form(...), description: str = Form(""), file: UploadFile = File(...)):
    try:
        os.makedirs("Timbre", exist_ok=True)

        allowed_types = ["audio/mpeg", "audio/wav", "audio/mp3", "audio/x-wav", "audio/m4a", "audio/mp4"]
        allowed_exts = [".mp3", ".wav", ".m4a", ".mp4"]
        file_ext = os.path.splitext(file.filename)[1].lower() if file.filename else ""
        
        print(f"上传的文件类型: {file.content_type}")
        print(f"文件扩展名: {file_ext}")
        
        if file.content_type not in allowed_types and file_ext not in allowed_exts:
            raise HTTPException(status_code=400, detail=f"不支持的音频格式: {file.content_type}，请上传MP3、WAV或M4A格式")

        temp_file = os.path.join("Timbre", f"temp_{uuid.uuid4()}_{file.filename}")
        print(f"临时文件路径: {temp_file}")
        with open(temp_file, "wb") as f:
            shutil.copyfileobj(file.file, f)

        voice_info = voice_manager.add_voice(name, temp_file, reference_text, description)
        print(f"音色信息: {voice_info}")

        return JSONResponse({
            "success": True,
            "voice": voice_info
        })

    except Exception as e:
        import traceback
        print(f"错误详情: {traceback.format_exc()}")
        raise HTTPException(status_code=500, detail=f"上传音色失败: {str(e)}")

@app.get("/api/voices")
async def get_voices():
    try:
        voices = voice_manager.get_voices()

        custom_voices = []
        for voice in voices:
            custom_voices.append({
                "id": voice["id"],
                "name": voice["name"],
                "description": voice.get("description", ""),
                "reference_text": voice.get("reference_text", ""),
                "created_at": voice.get("created_at", ""),
                "status": voice.get("status", "ready")
            })

        preset_voices = [
            {"id": voice_id, "name": display_name, "type": "preset"}
            for voice_id, display_name in Config.PRESET_VOICES.items()
        ]

        return JSONResponse({
            "preset": preset_voices,
            "custom": custom_voices
        })

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取音色列表失败: {str(e)}")

@app.delete("/api/voices/{voice_id}")
async def delete_voice(voice_id: str):
    try:
        if voice_manager.delete_voice(voice_id):
            return JSONResponse({"success": True, "message": "音色删除成功"})
        else:
            raise HTTPException(status_code=404, detail="未找到该音色")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"删除音色失败: {str(e)}")

@app.get("/api/presets")
async def get_preset_voices():
    return JSONResponse({
        "voices": [
            {"id": voice_id, "name": display_name}
            for voice_id, display_name in Config.PRESET_VOICES.items()
        ]
    })

@app.get("/api/user/info")
async def get_user_info():
    try:
        api_key = Config.API_KEY
        if not api_key or api_key == "your-api-key-here":
            return JSONResponse({"balance": "API Key未配置"})

        return JSONResponse({
            "balance": "查询成功",
            "status": "active"
        })
    except Exception as e:
        return JSONResponse({"balance": "查询失败"})

app.mount("/outputs", StaticFiles(directory="static/outputs"), name="outputs")
app.mount("/static", StaticFiles(directory="static"), name="static")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=42393)
