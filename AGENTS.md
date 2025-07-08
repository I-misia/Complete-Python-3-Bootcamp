# Agent Instructions for YouTube Downloader & Converter

## Project Overview

This project is a Streamlit web application that allows users to download videos from YouTube URLs and convert them to either MP4 (video) or MP3 (audio) formats.

Key technologies:
- Python
- Streamlit (for the web UI)
- Pytube (for interacting with YouTube)
- Pydub (for audio manipulation, relies on ffmpeg)

## Development Guidelines

1.  **Dependencies**:
    *   Python dependencies are managed in `requirements.txt`.
    *   `ffmpeg` is a crucial system-level dependency for `pydub`. Ensure it's installed and accessible in the environment where the app runs. Instructions are in the `README.md`.

2.  **File Structure**:
    *   `app.py`: Main application logic, including Streamlit UI, download functions, and conversion functions.
    *   `requirements.txt`: Python package dependencies.
    *   `downloads/`: This directory is created by `app.py` to store downloaded and converted files. It can be added to `.gitignore` if this were a version-controlled project.

3.  **Core Functionality**:
    *   `download_youtube_video(url, output_path)`: Handles downloading the best quality progressive MP4 stream from a given YouTube URL.
    *   `convert_to_mp3(video_filepath, output_path)`: Converts the input video file (expected to be MP4) to an MP3 audio file.

4.  **User Interface (Streamlit)**:
    *   The UI is defined in `app.py`.
    *   It should be kept simple and user-friendly.
    *   Error messages and status updates are important for user experience. Use Streamlit's alert/status components (`st.error`, `st.success`, `st.info`, `st.warning`, `st.spinner`).

5.  **Temporary File Handling**:
    *   Downloaded videos that are subsequently converted to MP3 are considered temporary and should be deleted after the MP3 is successfully created. This is currently implemented.
    *   Final output files (MP4s or MP3s requested by the user) are stored in the `downloads/` directory. No automatic cleanup of these final files is currently implemented (user manages this directory).

6.  **Error Handling**:
    *   Robust error handling is important, especially for network operations (downloading) and file operations (conversion).
    *   Catch specific exceptions where possible and provide informative messages to the user via the Streamlit interface.
    *   Pytube can raise various exceptions (e.g., related to video availability, age restrictions, network issues).

7.  **Testing**:
    *   Manual testing is the primary method for now:
        *   Test with various valid YouTube URLs.
        *   Test with URLs that might be problematic (e.g., private videos, age-restricted - though pytube might struggle here without login).
        *   Test both MP4 and MP3 conversion.
        *   Verify file cleanup (original MP4 removed after MP3 conversion).
        *   Check UI responsiveness and clarity of messages.
    *   Consider adding automated tests in the future if the application complexity grows.

8.  **Code Style**:
    *   Follow standard Python conventions (PEP 8).
    *   Keep functions focused on a single responsibility.
    *   Add comments and docstrings where necessary to clarify logic.

## Future Enhancements (Considerations)

*   Allowing users to select specific video resolutions/formats.
*   Batch downloading.
*   More sophisticated temporary file management (e.g., using a dedicated temp directory, cleaning up files older than X days).
*   Asynchronous operations for downloads/conversions to prevent UI blocking on long tasks (Streamlit has some support for this).
*   Option to download only audio streams directly from YouTube if available, rather than downloading video then converting.
*   Better handling of pytube errors for different video types (private, members-only, etc.).

Remember to update this `AGENTS.md` if significant changes are made to the project structure, core logic, or development practices.
