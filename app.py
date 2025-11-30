
# app.py
import os
from flask import Flask, request, send_from_directory, jsonify, render_template_string
from pathlib import Path
# choose your transcriber: either use whisper or speech_recognition
# whisper (faster/easier if you have GPU or want quality)
# pip install -U openai-whisper or whisper
try:
    import whisper
    WHISPER_AVAILABLE = True
    model = whisper.load_model("small")  # change model size as needed
except Exception:
    WHISPER_AVAILABLE = False

# fallback: speech_recognition (for file-based transcribe)
# pip install SpeechRecognition
import speech_recognition as sr

app = Flask(__name__)
UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)

RECORDER_HTML = """
<!doctype html>
<html>
<head>
  <meta charset="utf-8">
  <title>Recorder</title>
</head>
<body>
  <h3>Record & Upload (Chrome/Edge/Firefox)</h3>
  <button id="rec">Start Recording</button>
  <button id="stop" disabled>Stop</button>
  <p id="status"></p>
  <script>
    let recButton = document.getElementById('rec');
    let stopButton = document.getElementById('stop');
    let status = document.getElementById('status');
    let mediaRecorder, audioChunks;

    recButton.onclick = async () => {
      let stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      mediaRecorder = new MediaRecorder(stream);
      audioChunks = [];
      mediaRecorder.ondataavailable = e => audioChunks.push(e.data);
      mediaRecorder.onstop = async () => {
        let blob = new Blob(audioChunks, { type: 'audio/webm' });
        status.innerText = 'Uploading...';
        let fd = new FormData();
        // Convert webm to wav on server side, so just send webm
        fd.append('file', blob, 'recording.webm');
        let resp = await fetch('/upload', { method: 'POST', body: fd });
        let j = await resp.json();
        status.innerText = 'Server response: ' + JSON.stringify(j);
      };
      mediaRecorder.start();
      recButton.disabled = true;
      stopButton.disabled = false;
      status.innerText = 'Recording...';
    };

    stopButton.onclick = () => {
      mediaRecorder.stop();
      recButton.disabled = false;
      stopButton.disabled = true;
      status.innerText = 'Stopped. Uploading...';
    };
  </script>
</body>
</html>
"""

@app.route("/")
def index():
    return render_template_string(RECORDER_HTML)

@app.route("/upload", methods=["POST"])
def upload():
    f = request.files.get("file")
    if not f:
        return jsonify({"error": "no file"}), 400

    # save original file
    filename = f.filename
    save_path = UPLOAD_DIR / filename
    f.save(save_path)

    # convert to WAV (so speech libs can read) using ffmpeg (must be in container)
    wav_path = save_path.with_suffix(".wav")
    # install ffmpeg in devcontainer or system; command below assumes ffmpeg available
    cmd = f"ffmpeg -y -i {save_path} -ar 16000 -ac 1 {wav_path}"
    res = os.system(cmd)
    if res != 0 or not wav_path.exists():
        # if conversion failed, return error
        return jsonify({"error": "ffmpeg conversion failed"}), 500

    # Transcribe
    text = ""
    if WHISPER_AVAILABLE:
        # whisper returns pretty good transcripts
        try:
            result = model.transcribe(str(wav_path))
            text = result.get("text", "").strip()
        except Exception as e:
            return jsonify({"error": "whisper failed", "exc": str(e)}), 500
    else:
        # fallback: SpeechRecognition
        r = sr.Recognizer()
        with sr.AudioFile(str(wav_path)) as source:
            audio = r.record(source)
        try:
            text = r.recognize_google(audio)
        except sr.UnknownValueError:
            text = ""
        except Exception as e:
            return jsonify({"error": "speech_recognition failed", "exc": str(e)}), 500

    # Summarize using a quick heuristic (or integrate an LLM)
    summary = simple_summarize(text)

    return jsonify({"transcript": text, "summary": summary, "wav": str(wav_path)})

def simple_summarize(text, max_chars=400):
    # Minimal summarizer: split into sentences and keep leading ones (replace with LLM for better results)
    if not text:
        return ""
    sentences = text.split('. ')
    summary = '. '.join(sentences[:3])
    if len(summary) > max_chars:
        summary = summary[:max_chars].rsplit(' ', 1)[0] + '...'
    return summary

if __name__ == "__main__":
    # Run on 0.0.0.0 so Codespaces port forwarding works; use port 5000 or any forwarded port
    app.run(host="0.0.0.0", port=5000, debug=True)
