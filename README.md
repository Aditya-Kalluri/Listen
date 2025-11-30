# Listen
📘 Voice Summarizer (Browser Recorder → Flask Backend)

This project is a lightweight prototype of an AI-powered meeting assistant.
It listens to speech (recorded from your browser), sends the audio to a backend running in GitHub Codespaces, and returns:

Transcript (speech → text)

Summary (short bullet-point or sentence-level summary)

This project intentionally avoids using device microphones inside the Codespace (which is impossible) and instead relies on the browser’s microphone, making it portable, easy to test, and perfect for building toward an eventual physical wearable device.

🚀 Current Functionality
✔ Browser-based audio recording

The root route / serves an HTML page with a Start Recording and Stop button.

The browser uses MediaRecorder to capture audio via your laptop/phone microphone.

Recorded audio is uploaded to the backend via /upload.

✔ Flask backend

Accepts audio uploads (WebM format).

Converts audio to WAV using ffmpeg.

Performs speech-to-text using Whisper or SpeechRecognition.

Generates a summary of what was said (extractive or simple heuristic summarization).

Responds with JSON containing:

{
  "transcript": "...",
  "summary": "...",
  "wav": "uploads/recording.wav"
}

🏗 Project Structure
.
├── app.py              # Main server: upload handler, ASR, summary
├── uploads/            # Auto-created folder to store recorded audio
├── README.md           # This documentation
└── requirements.txt    # Python dependencies

🔧 Setup Instructions (GitHub Codespaces)
1. Install Python dependencies

In the Codespace terminal:

pip install -r requirements.txt

2. Install ffmpeg (required for audio conversion)

Codespaces uses Ubuntu-based containers:

sudo apt-get update
sudo apt-get install -y ffmpeg


Verify:

ffmpeg -version

3. Run the server
python app.py


You will see output like:

 * Running on http://0.0.0.0:5000

4. Forward the port

Go to the Ports tab in Codespaces

Forward Port 5000

Open the forwarded URL in your browser

🎤 Using the App

Open the forwarded URL:
You will see the recorder UI:

Start Recording

Stop

A status text field

Click Start Recording → speak normally

Click Stop

Wait for upload

You’ll see JSON output containing transcript and summary.

🧠 How It Works Internally
1. Audio Upload

The browser uploads the audio blob (recording.webm) to /upload.

2. Audio Conversion

ffmpeg converts it:

webm → wav (16kHz mono)

3. Transcription

The backend tries Whisper if installed:

whisper_model.transcribe("file.wav")


Else, it falls back to:

speech_recognition.Recognizer().recognize_google()

4. Summarization

The current version uses a very simple summarizer:

Splits transcript into sentences

Returns the first couple of sentences (extractive)

You can later extend this to LLMs (OpenAI / HuggingFace / on-device models).

🗂 Dependencies

requirements.txt should include:

Flask
SpeechRecognition
whisper   # optional, if using local whisper CPU model
transformers   # optional, if using local summarization models


Install them via:

pip install -r requirements.txt

🧩 Limitations (Current Phase)

No GPU support (GitHub Codespaces is CPU-only).

Whisper models run slower on CPU (use tiny/base).

Summarization is simple — not a true LLM yet.

No real-time streaming — uses chunked uploads.

No wearable/hardware component yet.

🔮 Future Improvements (Planned)

Replace extractive summarizer with LLM-based bullet-point summaries

Add noise suppression (RNNoise / webrtcvad)

Support continuous audio streaming

Add user authentication

Integrate with an ESP32 / Raspberry Pi pendant

Add “action items” extraction

Add “key moments” detection (emotion / intent)

❤️ Why This Exists

This prototype is the foundation for a future pendant-like wearable that:

Records conversations/meetings

Sends audio to a local or cloud processor

Returns bullet-point summaries

Runs privately and securely

Works with a physical Start/Stop button

This repo is the earliest working version of that concept.