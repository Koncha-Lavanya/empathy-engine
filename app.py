"""
app.py - Flask Web Interface for The Empathy Engine
Run with: python app.py
Then open: http://localhost:5000
"""

from flask import Flask, render_template, request, jsonify, send_from_directory
from engine import run_empathy_engine
import os
import time

app = Flask(__name__)

# Ensure audio output folder exists
os.makedirs("static/audio", exist_ok=True)


@app.route("/")
def index():
    """Serve the main web UI page."""
    return render_template("index.html")


@app.route("/generate", methods=["POST"])
def generate():
    """
    API endpoint that:
    1. Receives text from the frontend
    2. Runs the empathy engine pipeline
    3. Returns emotion data + audio file path as JSON
    """
    data = request.get_json()
    text = data.get("text", "").strip()

    if not text:
        return jsonify({"error": "No text provided"}), 400

    # Use a timestamped filename so each request gets a fresh file
    filename = f"output_{int(time.time())}.wav"
    output_path = f"static/audio/{filename}"

    try:
        result = run_empathy_engine(text, output_path=output_path)

        return jsonify({
            "emotion": result["emotion"]["emotion"],
            "polarity": result["emotion"]["polarity"],
            "intensity": result["emotion"]["intensity"],
            "rate": result["voice_params"]["rate"],
            "volume": result["voice_params"]["volume"],
            "description": result["voice_params"]["description"],
            "audio_url": f"/static/audio/{filename}"
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/static/audio/<filename>")
def serve_audio(filename):
    """Serve generated audio files."""
    return send_from_directory("static/audio", filename)


if __name__ == "__main__":
    print("\n Empathy Engine Web Server starting...")
    print("   Open http://localhost:5000 in your browser\n")
    app.run(debug=True, port=5000)
