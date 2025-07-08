# Main application file for the YouTube Downloader
import streamlit as st
import os
from pytube import YouTube
from pydub import AudioSegment

# --- Configuration ---
DOWNLOAD_FOLDER = "downloads"
os.makedirs(DOWNLOAD_FOLDER, exist_ok=True)

# --- Helper Functions ---

def download_youtube_video(url, output_path=DOWNLOAD_FOLDER):
    """Downloads a YouTube video."""
    try:
        yt = YouTube(url)
        stream = yt.streams.filter(progressive=True, file_extension='mp4').order_by('resolution').desc().first()
        if not stream:
            st.error("No suitable MP4 stream found for this video.")
            return None
        st.info(f"Downloading '{yt.title}'...")
        filepath = stream.download(output_path)
        st.success(f"Successfully downloaded '{yt.title}' to {filepath}")
        return filepath
    except Exception as e:
        st.error(f"Error downloading video: {e}")
        return None

def convert_to_mp3(video_filepath, output_path=DOWNLOAD_FOLDER):
    """Converts a video file to MP3."""
    if not video_filepath:
        return None
    try:
        st.info(f"Converting '{os.path.basename(video_filepath)}' to MP3...")
        audio = AudioSegment.from_file(video_filepath)
        mp3_filename = os.path.splitext(os.path.basename(video_filepath))[0] + ".mp3"
        mp3_filepath = os.path.join(output_path, mp3_filename)
        audio.export(mp3_filepath, format="mp3")
        st.success(f"Successfully converted to {mp3_filepath}")
        return mp3_filepath
    except Exception as e:
        st.error(f"Error converting to MP3: {e}")
        return None

# --- Streamlit App ---
st.set_page_config(page_title="YouTube Downloader & Converter", layout="centered")
st.title("🎬 YouTube Downloader & Converter 🎵")
st.markdown("Enter a YouTube URL, choose your desired format, and download!")

url = st.text_input("Enter YouTube URL:", placeholder="https://www.youtube.com/watch?v=...")
output_format = st.radio("Choose output format:", ("MP4 (Video)", "MP3 (Audio)"))

if 'download_pressed' not in st.session_state:
    st.session_state.download_pressed = False
if 'downloaded_filepath' not in st.session_state:
    st.session_state.downloaded_filepath = None
if 'converted_filepath' not in st.session_state:
    st.session_state.converted_filepath = None
if 'output_choice' not in st.session_state:
    st.session_state.output_choice = None


if st.button("Download and Convert", key="download_button"):
    if not url:
        st.warning("Please enter a YouTube URL.")
    else:
        st.session_state.download_pressed = True
        st.session_state.downloaded_filepath = None # Reset previous downloads
        st.session_state.converted_filepath = None
        st.session_state.output_choice = output_format

        with st.spinner("Processing... Please wait."):
            video_path = download_youtube_video(url)
            st.session_state.downloaded_filepath = video_path

            if video_path:
                if output_format == "MP3 (Audio)":
                    mp3_path = convert_to_mp3(video_path)
                    st.session_state.converted_filepath = mp3_path
                # For MP4, the downloaded video is already the target
                # No extra conversion step needed unless specific re-encoding is required

if st.session_state.download_pressed:
    final_filepath = None
    file_label = ""

    if st.session_state.output_choice == "MP3 (Audio)":
        final_filepath = st.session_state.converted_filepath
        file_label = "MP3 Audio File"
    elif st.session_state.output_choice == "MP4 (Video)":
        final_filepath = st.session_state.downloaded_filepath
        file_label = "MP4 Video File"

    if final_filepath and os.path.exists(final_filepath):
        st.markdown(f"---")
        st.markdown(f"**Your {file_label} is ready!**")
        with open(final_filepath, "rb") as fp:
            st.download_button(
                label=f"Download {os.path.basename(final_filepath)}",
                data=fp,
                file_name=os.path.basename(final_filepath),
                mime="audio/mpeg" if st.session_state.output_choice == "MP3 (Audio)" else "video/mp4"
            )
        # Clean up the original downloaded video if we converted to MP3
        if st.session_state.output_choice == "MP3 (Audio)" and st.session_state.downloaded_filepath and os.path.exists(st.session_state.downloaded_filepath):
            try:
                os.remove(st.session_state.downloaded_filepath)
                st.caption(f"Cleaned up temporary file: {os.path.basename(st.session_state.downloaded_filepath)}")
            except Exception as e:
                st.caption(f"Could not clean up temporary file {os.path.basename(st.session_state.downloaded_filepath)}: {e}")
    elif not final_filepath and st.session_state.downloaded_filepath and st.session_state.output_choice == "MP4 (Video)":
        # This case handles if MP4 was selected but something went wrong before the download button could be shown
        # (e.g. an error during download that was already displayed)
        pass # Error message already shown by download_youtube_video
    elif st.session_state.download_pressed and not (st.session_state.converted_filepath or st.session_state.downloaded_filepath) :
        st.info("Processing started, but no file was generated. Check error messages above.")


st.markdown("---")
st.markdown("Built with ❤️ using Python, Streamlit, Pytube & Pydub.")
st.markdown("*Note: Ensure you have the rights to download and convert the content.*")
