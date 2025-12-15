import asyncio
from pathlib import Path

import sounddevice as sd

import numpy as np
import wavio

from ..services.weather_service import get_weather, pretty_print_forecast
from ..services.calendar_service import create_event, list_events, get_event, update_event, delete_event
from ..services.asr_service import transcribe_file
from ..services.tts_service import text_to_speech
from ..utils.log_utils import setup_logger
from .nls_service import extract_event_info

logger = setup_logger()


def record_audio(filename: str = "input.wav", duration: float = 8.0, fs: int = 16000):
    """
    Record audio from the default microphone.
    """
    logger.info(f"Recording {duration} seconds of audio...")
    frames = int(duration * fs)
    audio = sd.rec(frames, samplerate=fs, channels=1, dtype="int16")
    sd.wait()
    wavio.write(filename, audio, fs, sampwidth=2)
    logger.info(f"Saved recording to {filename}")
    return Path(filename)


def play_audio(filename: str | Path):
    """
    Play a WAV file through the default output device.
    """
    logger.info(f"Playing audio from {filename}")
    wav = wavio.read(str(filename))
    data = wav.data.astype(np.int16)
    sd.play(data, wav.rate)
    sd.wait()


async def main():
    # 1. Record audio
    input_path = record_audio()

    # 2. Speech -> text (ASR)
    result = await transcribe_file(str(input_path))
    recognized_text = result.get("text", "").strip()
    logger.info(f"Recognized text: {recognized_text!r}")

    if not recognized_text:
        logger.warning("No text recognized, aborting TTS.")
        return

    # 3. Text -> speech (TTS)
    #reply_text = f"You said: {recognized_text}"
    text=recognized_text.lower()
    if "weather" in text:
        logger.info("Intent detected: Weather")
        place = text.split("weather")[1].strip()
        weather = get_weather(place)
        reply_text = pretty_print_forecast(weather)
    elif any(word in text for word in ["calendar", "events", "create", "update", "delete"]):
        logger.info("Intent detected: Calendar")
        event_info=extract_event_info(text)
        create_event(event_info["title"], event_info["description"], event_info["start_time"], event_info["end_time"], event_info["location"])
        events = list_events()
        if not events:
            reply_text = "No events found in the calendar."
        else:
            reply_text = "\n".join([f"{evt['title']}" for evt in events])
            logger.info(f"Calendar events: {events}")
    else:
        logger.info("Intent detected: Unknown")
        reply_text = f"You said: {recognized_text}"
    
    tts_path = await text_to_speech(reply_text)
    logger.info(f"TTS output saved to {tts_path}")

    # 4. Play output
    play_audio(tts_path)


if __name__ == "__main__":
    asyncio.run(main())
