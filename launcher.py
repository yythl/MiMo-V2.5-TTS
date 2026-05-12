import os
import sys
import uvicorn
from src.config import Config

def main():
    port = 42395
    print("启动 MiMo-V2.5-TTS Studio...")

    try:
        Config.validate()
        print("API Key已配置")
    except ValueError as e:
        print(f"警告: {e}")
        print("请在 .env 文件中设置 MIMO_API_KEY")

    os.makedirs("static/outputs", exist_ok=True)
    os.makedirs("Timbre", exist_ok=True)

    print(f"服务运行在 http://127.0.0.1:{port}")

    uvicorn.run(
        "src.api:app",
        host="127.0.0.1",
        port=port,
        reload=False
    )

if __name__ == "__main__":
    main()