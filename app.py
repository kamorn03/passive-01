"""
Thai Text-to-Speech Web Application
Backend API using FastAPI + Edge TTS
"""

from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, HTMLResponse
from pydantic import BaseModel
import edge_tts
import os
import uuid
import asyncio
import subprocess
from pathlib import Path

app = FastAPI(title="Thai TTS API", description="Text-to-Speech API for Thai Language")

# สร้างโฟลเดอร์สำหรับเก็บไฟล์เสียง
OUTPUT_DIR = Path("static/audio")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# เสียงภาษาไทยที่รองรับ (Microsoft Edge TTS)
THAI_VOICES = [
    {"id": "th-TH-PremwadeeNeural", "name": "เปรมวดี (ผู้หญิง)", "gender": "female"},
    {"id": "th-TH-NiwatNeural", "name": "นิวัฒน์ (ผู้ชาย)", "gender": "male"},
]

# เสียงภาษาอื่นที่เพิ่มเติม (สำหรับโฆษณา)
OTHER_VOICES = [
    {"id": "en-US-JennyNeural", "name": "Jenny (English Female)", "gender": "female"},
    {"id": "en-US-GuyNeural", "name": "Guy (English Male)", "gender": "male"},
    {"id": "zh-CN-XiaoxiaoNeural", "name": "Xiaoxiao (Chinese Female)", "gender": "female"},
    {"id": "ja-JP-NanamiNeural", "name": "Nanami (Japanese Female)", "gender": "female"},
]


class TTSRequest(BaseModel):
    text: str
    voice: str = "th-TH-PremwadeeNeural"
    rate: str = "+0%"  # -50% to +100%
    pitch: str = "+0Hz"  # -50Hz to +50Hz


class TTSResponse(BaseModel):
    success: bool
    audio_url: str = None
    filename: str = None
    error: str = None


@app.get("/", response_class=HTMLResponse)
async def home():
    """หน้าแรก"""
    return FileResponse("static/index.html")


@app.get("/api/voices")
async def get_voices():
    """รายการเสียงทั้งหมด"""
    return {
        "thai": THAI_VOICES,
        "other": OTHER_VOICES
    }


import sys

HELPER_SCRIPT = Path(__file__).parent / "tts_helper.py"


import tempfile


@app.post("/api/tts", response_model=TTSResponse)
async def text_to_speech(request: TTSRequest):
    """แปลงข้อความเป็นเสียง"""
    text_file = None
    try:
        if not request.text or not request.text.strip():
            raise HTTPException(status_code=400, detail="กรุณาใส่ข้อความ")

        # สร้างชื่อไฟล์
        filename = f"tts_{uuid.uuid4().hex[:8]}.mp3"
        filepath = OUTPUT_DIR / filename

        # Write text to file to avoid encoding issues with subprocess
        text_file = str(OUTPUT_DIR / f"text_{uuid.uuid4().hex[:8]}.txt")
        with open(text_file, 'w', encoding='utf-8') as f:
            f.write(request.text.strip())

        # Run helper script via subprocess
        cmd = [
            sys.executable,
            str(HELPER_SCRIPT),
            text_file,
            request.voice,
            request.rate,
            request.pitch,
            str(filepath)
        ]

        result = await asyncio.to_thread(
            subprocess.run, cmd, capture_output=True, timeout=60
        )

        if result.returncode != 0:
            raise Exception(result.stderr.decode('utf-8', errors='replace') if result.stderr else "TTS generation failed")

        # Verify file was created
        if not filepath.exists() or filepath.stat().st_size == 0:
            raise Exception("Audio file was not generated")

        return TTSResponse(
            success=True,
            audio_url=f"/static/audio/{filename}",
            filename=filename
        )

    except subprocess.TimeoutExpired:
        return TTSResponse(success=False, error="TTS generation timed out")
    except Exception as e:
        return TTSResponse(success=False, error=str(e))
    finally:
        # Clean up temp file
        if text_file and os.path.exists(text_file):
            os.unlink(text_file)


@app.get("/api/download/{filename}")
async def download_audio(filename: str):
    """ดาวน์โหลดไฟล์เสียง"""
    filepath = OUTPUT_DIR / filename
    if not filepath.exists():
        raise HTTPException(status_code=404, detail="ไม่พบไฟล์")

    return FileResponse(
        path=filepath,
        media_type="audio/mpeg",
        filename=filename
    )


# Mount static files
app.mount("/static", StaticFiles(directory="static"), name="static")


if __name__ == "__main__":
    import uvicorn
    port = int(os.environ.get("PORT", 3000))
    uvicorn.run(app, host="0.0.0.0", port=port)
