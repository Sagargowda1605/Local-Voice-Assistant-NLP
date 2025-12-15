from __future__ import annotations

import asyncio
from pathlib import Path
import pyttsx3

from ..helpers.config import TTS_OUTPUT_PATH
from ..utils.log_utils import setup_logger  

logger = setup_logger()
_engine = None


def _get_engine() -> pyttsx3.Engine:
    """
    Lazily initialize the pyttsx3 engine.
    """
    global _engine
    if _engine is None:
        logger.info("Initializing pyttsx3 TTS engine")
        _engine = pyttsx3.init()
        # Optional: tweak voice properties
        _engine.setProperty("rate", 150)       # speaking speed
        _engine.setProperty("volume", 1.0)     # 0.0 to 1.0

        voices = _engine.getProperty("voices")
        try:
            # Change this index to 0 for Male, 1 for Female
            _engine.setProperty("voice", voices[1].id) 
        except IndexError:
            logger.warning("Could not set specific voice index (using default).")
    return _engine


async def text_to_speech(text: str, output_path: str | Path | None = None) -> Path:
    """
    Convert text to speech using pyttsx3 and save to a WAV file.
    Returns the output path.
    """
    if output_path is None:
        output_path = Path(TTS_OUTPUT_PATH)
    else:
        output_path = Path(output_path)

    def run():

        try:
            engine=pyttsx3.init()
            engine.setProperty("rate", 150)       # speaking speed
            engine.setProperty("volume", 1.0)     # 0.0 to 1.0

            voices = engine.getProperty("voices")
            try:
                # Change this index to 0 for Male, 1 for Female
                engine.setProperty("voice", voices[1].id) 
            except IndexError:
                logger.warning("Could not set specific voice index (using default).")
        except Exception as e:
            logger.error(f"Failed to initialize TTS engine: {e}")
            return None
        try:
            logger.info(f"TTS (pyttsx3) synthesizing to {output_path}")
            engine.save_to_file(text, str(output_path))
            engine.runAndWait()
        except Exception as e:
            logger.error(f"Failed to synthesize TTS: {e}")
            return None
        finally:
          if 'engine' in locals():
                engine.stop()
                del engine

    await asyncio.to_thread(run)
    return output_path
