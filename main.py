
import speech_recognition as sr
from transformers import pipeline

# Load a pretrained summarization model
summarizer = pipeline("summarization", model="facebook/bart-large-cnn")

# Speech recognizer
recognizer = sr.Recognizer()

conversation_text = ""   # Stores running transcript

def summarize(text):
    if len(text.strip()) == 0:
        return ""
    summary = summarizer(text, max_length=60, min_length=20, do_sample=False)
    return summary[0]["summary_text"]

print("🎙️ Listening… Speak into your microphone.")

with sr.Microphone() as source:
    recognizer.adjust_for_ambient_noise(source)

    while True:
        try:
            print("\nListening for speech...")
            audio = recognizer.listen(source)

            print("Transcribing…")
            transcript = recognizer.recognize_google(audio)
            print("You said:", transcript)

            # Add to conversation buffer
            conversation_text += " " + transcript

            # Summarize after every update
            print("\n🔎 Summary so far:")
            print(summarize(conversation_text))

        except sr.UnknownValueError:
            print("Couldn’t understand audio.")
        except KeyboardInterrupt:
            print("\nStopped listening.")
            break
