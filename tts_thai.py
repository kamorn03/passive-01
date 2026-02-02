"""
Thai Text-to-Speech using PyThaiTTS
พิมพ์ข้อความภาษาไทย แล้วโปรแกรมจะพูดตาม
"""

from pythaitts import TTS
import sounddevice as sd
import numpy as np
from scipy.io import wavfile
import os

# โมเดลและเสียงที่มีให้เลือก
MODELS = {
    "1": {
        "name": "Lunarlist ONNX (Default)",
        "pretrained": None,
        "speakers": None
    },
    "2": {
        "name": "VachanaTTS",
        "pretrained": "VachanaTTS",
        "speakers": {
            "1": ("th_f_1", "ผู้หญิง 1"),
            "2": ("th_m_1", "ผู้ชาย 1"),
            "3": ("th_f_2", "ผู้หญิง 2"),
            "4": ("th_m_2", "ผู้ชาย 2"),
        }
    },
    "3": {
        "name": "KhanomTan",
        "pretrained": "KhanomTan",
        "speakers": {
            "1": ("Linda", "Linda"),
        }
    }
}

OUTPUT_FILE = "output.wav"


def play_audio(filename: str):
    """เล่นไฟล์เสียง WAV"""
    try:
        sample_rate, audio_data = wavfile.read(filename)
        sd.play(audio_data, sample_rate)
        sd.wait()
    except Exception as e:
        print(f"ไม่สามารถเล่นเสียงได้: {e}")
        print(f"ไฟล์เสียงถูกบันทึกไว้ที่: {filename}")


def select_model():
    """ให้ผู้ใช้เลือกโมเดล"""
    print("\nเลือกโมเดล:")
    for key, model in MODELS.items():
        print(f"  {key}. {model['name']}")

    choice = input("\nเลือกโมเดล (1/2/3) [default: 1]: ").strip() or "1"
    if choice not in MODELS:
        choice = "1"

    return choice


def select_speaker(model_choice: str):
    """ให้ผู้ใช้เลือกเสียง"""
    model = MODELS[model_choice]

    if model["speakers"] is None:
        return None

    print("\nเลือกเสียง:")
    for key, (speaker_id, name) in model["speakers"].items():
        print(f"  {key}. {name}")

    choice = input("\nเลือกเสียง [default: 1]: ").strip() or "1"
    if choice not in model["speakers"]:
        choice = "1"

    return model["speakers"][choice][0]


def main():
    print("=" * 50)
    print("  Thai Text-to-Speech (PyThaiTTS)")
    print("  พิมพ์ข้อความภาษาไทย แล้วโปรแกรมจะพูดตาม")
    print("=" * 50)

    # เลือกโมเดล
    model_choice = select_model()
    model = MODELS[model_choice]
    print(f"\nใช้โมเดล: {model['name']}")

    # เลือกเสียง (ถ้ามี)
    speaker = select_speaker(model_choice)
    if speaker:
        print(f"ใช้เสียง: {speaker}")

    # สร้าง TTS instance
    print("\nกำลังโหลดโมเดล...")
    try:
        if model["pretrained"]:
            tts = TTS(pretrained=model["pretrained"])
        else:
            tts = TTS()
        print("โหลดโมเดลสำเร็จ!")
    except Exception as e:
        print(f"ไม่สามารถโหลดโมเดลได้: {e}")
        return

    print()
    print("พิมพ์ 'exit' หรือ 'quit' เพื่อออกจากโปรแกรม")
    print("-" * 50)

    while True:
        try:
            text = input("\nพิมพ์ข้อความ: ").strip()

            if text.lower() in ["exit", "quit", "ออก"]:
                print("ขอบคุณที่ใช้งาน!")
                break

            if not text:
                print("กรุณาพิมพ์ข้อความ")
                continue

            print("กำลังสร้างเสียง...")

            # สร้างเสียง
            if speaker:
                tts.tts(text, speaker_idx=speaker, filename=OUTPUT_FILE)
            else:
                tts.tts(text, filename=OUTPUT_FILE)

            print("กำลังเล่นเสียง...")
            play_audio(OUTPUT_FILE)
            print(f"บันทึกไฟล์เสียงที่: {OUTPUT_FILE}")

        except KeyboardInterrupt:
            print("\nออกจากโปรแกรม")
            break
        except Exception as e:
            print(f"เกิดข้อผิดพลาด: {e}")


if __name__ == "__main__":
    main()
