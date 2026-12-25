import os
import logging
# from google.cloud import speech_v1p1beta1 as speech
from google.cloud import speech
import google.generativeai as genai

# Configure logging
logging.basicConfig(level=logging.INFO)

# Set credentials
os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = "accounts_key1.json"

# Configure Gemini
genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))


def transcribe_audio(gcs_uri: str) -> str:
    """
    Convert audio stored in GCS (WhatsApp .ogg) to Hindi+English text.
    """

    client = speech.SpeechClient()

    audio = speech.RecognitionAudio(uri=gcs_uri)

    config = speech.RecognitionConfig(
        encoding=speech.RecognitionConfig.AudioEncoding.OGG_ACME,
        sample_rate_hertz=16000,              # WhatsApp audios are usually 16kHz
        audio_channel_count=1,
        language_code="hi-IN",                # ✅ Primary Hindi
        alternative_language_codes=["en-US"], # ✅ English fallback
        enable_automatic_punctuation=True,
        model="default"
    )

    logging.info(f"🎙️ Transcribing (hi-IN + en-US) from {gcs_uri}")
    response = client.recognize(config=config, audio=audio)

    transcript = " ".join([result.alternatives[0].transcript for result in response.results])
    logging.info(f"📝 Transcript: {transcript}")
    return transcript


def generate_summary(transcript: str) -> str:
    """
    Summarize Hindi-English mixed transcript into short 3-4 sentence para.
    """
    model = genai.GenerativeModel("gemini-2.5-flash")

    prompt = f"""
You are an assistant for pharmaceutical field insights.
Read the transcript (which may be in Hindi, English, or both) and create a concise summary
in **3–4 short sentences**.

- If transcript is in Hindi → Write summary in English.
- If transcript is in English → write summary in English.
- If transcript mixes both → keep Hindi in Hindi and brand names/products in English.

Transcript:
{transcript}
"""

    logging.info("✨ Generating bilingual summary...")
    response = model.generate_content(prompt)

    summary = response.text.strip()
    logging.info(f"📄 Summary: {summary}")
    return summary
# write summary in Hindi (Devanagari script). ----- instead of English