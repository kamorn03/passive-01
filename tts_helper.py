#!/usr/bin/env python
"""Helper script to generate TTS audio"""
import sys
import asyncio
import edge_tts


async def generate(text: str, voice: str, rate: str, pitch: str, output: str):
    communicate = edge_tts.Communicate(text=text, voice=voice, rate=rate, pitch=pitch)
    await communicate.save(output)


if __name__ == "__main__":
    if len(sys.argv) != 6:
        print("Usage: tts_helper.py <text_file> <voice> <rate> <pitch> <output>", file=sys.stderr)
        sys.exit(1)

    text_file, voice, rate, pitch, output = sys.argv[1:6]

    # Read text from file (UTF-8 encoded)
    with open(text_file, 'r', encoding='utf-8') as f:
        text = f.read()

    asyncio.run(generate(text, voice, rate, pitch, output))
