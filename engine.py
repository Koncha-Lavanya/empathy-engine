"""
engine.py - Core logic for The Empathy Engine
Handles emotion detection and voice parameter modulation
"""

from textblob import TextBlob
import pyttsx3
import os

# ── Emotion Detection ──────────────────────────────────────────────────────────

def detect_emotion(text):
    """
    Analyzes text and returns emotion category + intensity score.
    
    Categories:
        - 'happy'      → polarity > 0.3
        - 'excited'    → polarity > 0.6  (bonus: granular emotion)
        - 'neutral'    → polarity between -0.3 and 0.3
        - 'sad'        → polarity < -0.3
        - 'frustrated' → polarity < -0.6  (bonus: granular emotion)
    
    Returns:
        dict: { 'emotion': str, 'polarity': float, 'intensity': float }
    """
    blob = TextBlob(text)
    polarity = blob.sentiment.polarity      # -1.0 to +1.0
    subjectivity = blob.sentiment.subjectivity  # 0.0 to 1.0

    # Determine emotion category
    if polarity > 0.6:
        emotion = "excited"
    elif polarity > 0.3:
        emotion = "happy"
    elif polarity < -0.6:
        emotion = "frustrated"
    elif polarity < -0.3:
        emotion = "sad"
    else:
        emotion = "neutral"

    # Intensity: how strong is the emotion (0.0 to 1.0)
    intensity = abs(polarity)

    return {
        "emotion": emotion,
        "polarity": round(polarity, 3),
        "intensity": round(intensity, 3),
        "subjectivity": round(subjectivity, 3)
    }


# Emotion → Voice Parameter Mapping 

def get_voice_params(emotion_data):
    """
    Maps emotion + intensity to specific voice parameters.
    
    Parameters modulated:
        - rate   : Speed of speech (words per minute)
        - volume : Loudness (0.0 to 1.0)
        - pitch  : Not directly supported by pyttsx3 on all OS,
                   but we store it for reference/SSML use.
    
    Intensity scaling: stronger emotion = more extreme parameters.
    """
    emotion = emotion_data["emotion"]
    intensity = emotion_data["intensity"]  # 0 to 1

    # Base configurations per emotion
    base_configs = {
        "excited": {
            "rate": 200,
            "volume": 1.0,
            "pitch": 220,
            "description": "Fast, loud, high energy"
        },
        "happy": {
            "rate": 175,
            "volume": 0.9,
            "pitch": 180,
            "description": "Upbeat and warm"
        },
        "neutral": {
            "rate": 150,
            "volume": 0.8,
            "pitch": 150,
            "description": "Calm and clear"
        },
        "sad": {
            "rate": 120,
            "volume": 0.65,
            "pitch": 120,
            "description": "Slow and quiet"
        },
        "frustrated": {
            "rate": 130,
            "volume": 0.95,
            "pitch": 100,
            "description": "Tense and heavy"
        }
    }

    config = base_configs.get(emotion, base_configs["neutral"]).copy()

    # Bonus: Intensity Scaling
    # The stronger the emotion, the more extreme the vocal shift
    if emotion in ["excited", "happy"]:
        config["rate"] = int(config["rate"] + (intensity * 30))   # up to +30 wpm
        config["volume"] = min(1.0, config["volume"] + intensity * 0.1)

    elif emotion in ["sad", "frustrated"]:
        config["rate"] = int(config["rate"] - (intensity * 20))   # up to -20 wpm
        config["volume"] = max(0.5, config["volume"] - intensity * 0.1)

    return config


# Text-to-Speech Output 

def speak_and_save(text, voice_params, output_path="output.wav"):
    try:
        engine = pyttsx3.init(driverName='espeak')
    except Exception:
        engine = pyttsx3.init()

    try:
        voices = engine.getProperty('voices')
        if voices:
            engine.setProperty('voice', voices[0].id)
    except Exception:
        pass

    engine.setProperty('rate', voice_params["rate"])
    engine.setProperty('volume', voice_params["volume"])

    engine.save_to_file(text, output_path)
    engine.runAndWait()
    engine.stop()

    return output_path

#  Main Pipeline 

def run_empathy_engine(text, output_path="static/audio/output.wav"):
    """
    Full pipeline: text → emotion → voice params → audio file.

    Args:
        text (str): Input text
        output_path (str): Where to save the audio

    Returns:
        dict: Full result with emotion info, voice params, and audio path
    """
    # Step 1: Detect emotion
    emotion_data = detect_emotion(text)

    # Step 2: Map emotion to voice parameters
    voice_params = get_voice_params(emotion_data)

    # Step 3: Ensure output directory exists
    os.makedirs(os.path.dirname(output_path), exist_ok=True)

    # Step 4: Generate and save audio
    speak_and_save(text, voice_params, output_path)

    return {
        "text": text,
        "emotion": emotion_data,
        "voice_params": voice_params,
        "audio_file": output_path
    }


#  CLI Mode

if __name__ == "__main__":
    print("=" * 50)
    print("   THE EMPATHY ENGINE - CLI Mode")
    print("=" * 50)

    user_text = input("\nEnter your text: ").strip()
    if not user_text:
        print("No text entered. Exiting.")
        exit()

    result = run_empathy_engine(user_text, output_path="output.wav")

    print(f"\n Emotion Detected : {result['emotion']['emotion'].upper()}")
    print(f"   Polarity Score   : {result['emotion']['polarity']}")
    print(f"   Intensity        : {result['emotion']['intensity']}")
    print(f"\n🎙 Voice Parameters :")
    print(f"   Rate (speed)     : {result['voice_params']['rate']} wpm")
    print(f"   Volume           : {result['voice_params']['volume']}")
    print(f"   Style            : {result['voice_params']['description']}")
    print(f"\n✅ Audio saved to   : {result['audio_file']}")
