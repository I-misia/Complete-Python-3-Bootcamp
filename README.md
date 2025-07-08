# YouTube Downloader & Converter

This Streamlit application allows you to download YouTube videos as MP4 files or convert them to MP3 audio files.

## Features

- Download YouTube videos by providing a URL.
- Choose output format:
    - MP4 (video)
    - MP3 (audio)
- Simple web interface.
- Progress indication during download and conversion.
- Download link for the processed file.

## Setup and Installation

### Prerequisites

- Python 3.7+
- `ffmpeg`: This is a system dependency required by `pydub` for audio processing.

   **On Debian/Ubuntu:**
   ```bash
   sudo apt-get update
   sudo apt-get install ffmpeg
   ```

   **On macOS (using Homebrew):**
   ```bash
   brew install ffmpeg
   ```

   **On Windows:**
   Download `ffmpeg` from the official website and add it to your system's PATH.

### Installation

1.  **Clone the repository (or download the files):**
    ```bash
    # If this were a git repo
    # git clone <repository_url>
    # cd youtube-downloader-converter
    ```
    (Assuming you have `app.py` and `requirements.txt` in the current directory)

2.  **Create a virtual environment (recommended):**
    ```bash
    python -m venv venv
    source venv/bin/activate  # On Windows: venv\Scripts\activate
    ```

3.  **Install Python dependencies:**
    ```bash
    pip install -r requirements.txt
    ```

## Usage

1.  **Run the Streamlit application:**
    ```bash
    streamlit run app.py
    ```

2.  Open your web browser and navigate to the URL provided by Streamlit (usually `http://localhost:8501`).

3.  **Using the App:**
    - Paste the YouTube video URL into the input field.
    - Select your desired output format (MP4 or MP3).
    - Click the "Download and Convert" button.
    - Wait for the processing to complete.
    - A download button for your file will appear. Click it to save the file.

## File Storage

- Downloaded and converted files are saved in a `downloads` folder created in the same directory as `app.py`.
- If converting to MP3, the originally downloaded MP4 file is automatically deleted after successful conversion.

## Dependencies

- `streamlit`: For the web interface.
- `pytube`: For downloading YouTube videos.
- `pydub`: For audio conversion (MP3).

## Disclaimer

This tool is for personal and educational use only. Please ensure you have the necessary rights to download and convert any content from YouTube. Respect copyright laws.
