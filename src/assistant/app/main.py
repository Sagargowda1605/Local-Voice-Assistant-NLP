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

async def ask_for_event_details(question:str)->str:
    
    tts_path= await text_to_speech(question)
    play_audio(tts_path)
    logger.info("Waiting for user input...")
    audio=record_audio(duration=3.0)
    result = await transcribe_file(str(audio))
    recognized_text = result.get("text", "").strip()
    logger.info(f"Recognized text: {recognized_text!r}")
    return recognized_text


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
        title=await ask_for_event_details("What is the name of the event")
        description=await ask_for_event_details("What is the description of the event")
        start_time=await ask_for_event_details("What is the start time of the event")
        end_time=await ask_for_event_details("What is the end time of the event")
        location=await ask_for_event_details("What is the location of the event")
        create_event(title, description, start_time, end_time, location)
        events = list_events()
        if not events:
            reply_text = "No events found in the calendar."
        else:
            reply_text = "\n".join([f"{evt['title']}" for evt in events])
    else:
        logger.info("Intent detected: Unknown")
        reply_text = f"You said: {recognized_text}"
    
    tts_path = await text_to_speech(reply_text)
    logger.info(f"TTS output saved to {tts_path}")

    # 4. Play output
    play_audio(tts_path)


if __name__ == "__main__":
    asyncio.run(main())
