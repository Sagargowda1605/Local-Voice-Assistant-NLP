Installation Guide

1. Download the Project

Download or clone the full project folder:

git clone (https://github.com/DataDragon-hub/NLS_VA)
cd NLS_VA


Or unzip the provided folder and open it in a terminal.

2. Create and Activate a Virtual Environment

python -m venv .venv
.\.venv\Scripts\Activate.ps1


After activation, you should see:

(.venv)

3. Upgrade pip
python -m pip install --upgrade pip wheel setuptools

4. Install All Required Packages

4.1 Whisper ASR + audio recording
pip install sounddevice wavio openai-whisper

4.2 Install PyTorch (CPU version)
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cpu

4.3 Install Text-to-Speech (pyttsx3)
pip install pyttsx3

4.4 Install API utilities
pip install requests pandas

5. Configure Calendar API

Edit the file:

src/assistant/helpers/config.py

Set your team’s calendar ID:

CALENDAR_ID = "your_team_id"

This ID must be the same for everyone in your group.

6. Run the System
6.1 Run the voice assistant (ASR + TTS)
python -m src.assistant.app.main

This will:

record 5 seconds of audio

transcribe it using Whisper

generate speech output (tts_output.wav)

play it automatically

6.2 Test the Weather and Calendar APIs
python -m src.assistant.app.test_apis

You will see a menu:

1) Test Weather API
2) Test Calendar API

Choose 1 → test weather
Choose 2 → test calendar (create/list/update/delete)