# 🎙 The Empathy Engine
An AI-powered service that detects the emotion in a text input and speaks it back using a dynamically modulated voice that matches the detected feeling.


##  What It Does

1. You type a sentence
2. The engine analyzes the **emotion** (Excited / Happy / Neutral / Sad / Frustrated)
3. It maps that emotion to **voice parameters** (speed + volume)
4. It generates a **playable audio file** with a voice that sounds like it feels the emotion
5. A **web UI** lets you hear it instantly in your browser


##  Project Structure

```
empathy_engine/
├── app.py              ← Flask web server
├── engine.py           ← Core logic (emotion detection + TTS)
├── templates/
│   └── index.html      ← Web interface
├── static/
│   └── audio/          ← Generated audio files saved here
└── requirements.txt    ← Python dependencies
```


##  Setup Instructions

### Step 1 — Clone or download this project

### Step 2 — Install dependencies
```bash
pip install -r requirements.txt
```

### Step 3 — Download TextBlob language data (one time only)
```bash
python -m textblob.download_corpora
```

### Step 4 — Run the web app
```bash
python app.py
```

### Step 5 — Open in browser
```
http://localhost:5000
```

## CLI Mode (No browser needed)

You can also run it directly from the terminal:
```bash
python engine.py
```
It will ask you to type text and save the audio as `output.wav`.


## Design Choices

### Emotion Detection — TextBlob
- Used `TextBlob.sentiment.polarity` which returns a score from **-1.0 to +1.0**
- Thresholds:
  - `> 0.6` → **Excited**
  - `> 0.3` → **Happy**
  - `-0.3 to 0.3` → **Neutral**
  - `< -0.3` → **Sad**
  - `< -0.6` → **Frustrated**

### Voice Modulation — pyttsx3
- Two parameters are modulated: **Rate (speed)** and **Volume**
- Mapping logic:

| Emotion    | Speed (wpm) | Volume | Style              |
|------------|-------------|--------|--------------------|
| Excited    | ~230        | 1.0    | Fast, loud, high energy |
| Happy      | ~205        | 0.9    | Upbeat and warm    |
| Neutral    | 150         | 0.8    | Calm and clear     |
| Sad        | ~100        | 0.65   | Slow and quiet     |
| Frustrated | ~117        | 0.95   | Tense and heavy    |

### Intensity Scaling (Bonus Feature)
- The **intensity** (absolute value of polarity) scales the voice further
- "This is good" → slight speed increase
- "This is the BEST news ever!!!" → much higher speed increase

### Granular Emotions (Bonus Feature)
- 5 emotion categories instead of just 3 (Excited + Frustrated added)


##  Dependencies

| Library   | Purpose                        |
|-----------|--------------------------------|
| textblob  | Sentiment / emotion detection  |
| pyttsx3   | Offline text-to-speech engine  |
| flask     | Web interface                  |


## Screenshots

[Screenshot 1] (screenshot1.png)
[Screenshot 2] (screenshot2.png)

##  System Notes

- `pyttsx3` works **fully offline** — no API keys needed
- Audio is saved as `.wav` in `static/audio/`
- Tested on Windows and Linux
- On Linux, need: `sudo apt-get install espeak`
