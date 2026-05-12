# MiMo-V2.5-TTS Studio

一个基于小米 MiMo V2.5 大模型的文字转语音 Web 应用，提供音色克隆、声音设计等高级功能。如果喜欢本项目，请给本项目一个⭐，万分感谢。

## 功能特性

### 1. 文字转语音合成
- 支持多种预设音色（冰糖、茉莉、苏打、白桦等）
- 支持多种输出格式（WAV、MP3、PCM16）
- 可选 style 参数调整语音风格
- 简洁直观的用户界面

### 2. 声音克隆
- 上传参考音频文件（支持 MP3、WAV、M4A 格式）
- 填写音色名称、参考文本和描述
- 克隆后的音色可重复使用

### 3. 声音设计
- 通过文字描述生成自定义音色
- 描述想要的音色特征（如：甜美、清澈、成熟）
- 基于描述生成独特的声音

### 4. 多 API Key 管理
- 在设置页面管理多个 API Key
- 验证通过的 Key 可保存，下次直接选择使用
- 无需重复输入和验证

## 技术架构

- **后端**: FastAPI (Python)
- **前端**: HTML/CSS/JavaScript
- **接口**: RESTful API
- **AI 引擎**: 小米 MiMo V2.5

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 配置 API Key

复制 `.env.example` 为 `.env`，然后在文件中配置你的 MiMo API Key：

```
MIMO_API_KEY=your-api-key-here
```

或者，你可以先启动应用，然后在网页的设置页面中添加和管理 API Key。

### 3. 启动应用

```bash
python launcher.py
```

或在 Windows 上双击运行 `启动应用.bat` 文件。

### 4. 访问应用

打开浏览器访问 http://127.0.0.1:42395

## 项目结构

```
MiMo-V2.5-TTS/
├── src/
│   ├── api.py          # FastAPI 主服务
│   ├── client.py       # MiMo API 客户端
│   ├── config.py       # 配置文件
│   └── voice_manager.py # 音色管理器
├── static/
│   ├── index.html      # 主页面
│   ├── script.js       # 前端逻辑
│   └── style.css       # 样式文件
├── Timbre/             # 自定义音色存储
├── launcher.py         # 启动脚本
├── requirements.txt    # Python 依赖
└── 启动应用.bat        # Windows 快捷启动
```

## API 接口

### 文字转语音
```
POST /api/tts
Content-Type: application/json
{
  "text": "要合成的文字",
  "voice": "音色名称",
  "format": "wav",
  "style": "风格描述",
  "api_key": "API Key"
}
```

### 声音设计
```
POST /api/voice-design
Content-Type: application/json
{
  "voice_description": "音色描述",
  "text": "要合成的文字",
  "format": "wav",
  "api_key": "API Key"
}
```

### 上传音色
```
POST /api/upload-voice
Content-Type: multipart/form-data
name: 音色名称
reference_text: 参考文本
description: 音色描述
file: 音频文件
```

## 许可证

本项目仅供学习和研究使用。

## 注意事项

- 请确保你的 API Key 有足够的配额
- 参考音频建议长度为 3-30 秒
- 上传的音频文件最大支持 50MB

## 联系方式

如有问题或建议，欢迎提交 Issue。联系我邮箱：3127695049@qq.com
