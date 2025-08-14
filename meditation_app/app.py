import os
from flask import Flask, render_template
import numpy as np
from scipy.io.wavfile import write

app = Flask(__name__)

# --- File Paths ---
# Assumes the app is run from the repository root.
AUDIO_DIR = os.path.join('meditation_app', 'static', 'audio')
WHITE_NOISE_FILE = os.path.join(AUDIO_DIR, 'white_noise.wav')

def generate_white_noise():
    """Generates a 10-second white noise audio file."""
    if not os.path.exists(AUDIO_DIR):
        os.makedirs(AUDIO_DIR)

    samplerate = 44100  # samples per second
    duration = 10  # seconds

    # Generate random noise (float32 format is fine for wav)
    noise = np.random.uniform(-0.8, 0.8, size=(samplerate * duration,)).astype(np.float32)

    try:
        write(WHITE_NOISE_FILE, samplerate, noise)
        print(f"Generated white noise file at: {WHITE_NOISE_FILE}")
    except Exception as e:
        print(f"Error generating white noise file: {e}")

@app.route('/')
def index():
    """Serves the main page."""
    return render_template('index.html')

if __name__ == '__main__':
    # Generate the white noise file on startup if it doesn't exist
    if not os.path.exists(WHITE_NOISE_FILE):
        print("White noise file not found. Generating a new one...")
        generate_white_noise()
    else:
        print("White noise file already exists.")

    app.run(host='0.0.0.0', port=5000, debug=True)
