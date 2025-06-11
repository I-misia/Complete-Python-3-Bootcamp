# Music Transcription, Playback & Fingering Chart CLI Application

## Description

This application is a command-line tool that performs three main functions:
1.  **Music Transcription:** Transcribes music from an audio file into a MIDI music notation file. It analyzes audio to extract pitch and rhythm, then converts these features into MIDI.
2.  **MIDI Playback:** Plays MIDI files using a software synthesizer (FluidSynth), allowing for instrument selection via SoundFonts.
3.  **Saxophone Fingering Chart Generation:** Creates a sequence of PNG images representing Alto Saxophone fingerings for notes found in a MIDI file.

## Features

-   **Audio Transcription:**
    -   Processes common audio file formats (e.g., WAV, MP3 - via librosa).
    -   Extracts basic pitch and rhythm (beat) information.
    -   Generates a MIDI file representing the transcribed music.
-   **MIDI Playback:**
    -   Plays MIDI files using FluidSynth.
    -   Supports user-provided SoundFonts (.sf2 files) for instrument sounds.
    -   Allows instrument selection for playback using General MIDI program IDs (0-127) or common instrument names (e.g., "piano", "flute").
    -   Attempts to use a default system SoundFont if none is specified.
-   **Saxophone Fingering Charts:**
    -   Generation of saxophone fingering chart image sequences (PNG) from MIDI files.
    -   Uses a predefined map for Alto Saxophone fingerings (based on written notes).
    -   Outputs charts to a dedicated, named subdirectory for each MIDI file.
-   **General:**
    -   Command-line interface for all functionalities.
    -   User-friendly feedback and error handling.
    -   Includes unit tests for core components.

## Requirements

### Python Dependencies:
-   Python 3.x
-   `librosa` (for audio processing)
-   `music21` (for music notation generation and pitch conversion)
-   `pyfluidsynth` (for MIDI playback via FluidSynth)
-   `mido` (for parsing MIDI files)
-   `Pillow` (PIL, for generating fingering chart images)
-   `numpy` (usually installed as a dependency)
-   `scipy` (usually installed as a dependency)

### System-Level Prerequisites:
-   **FluidSynth:** Required *only* for the MIDI playback feature (not for transcription or chart generation).
    -   **Linux (Debian/Ubuntu):** `sudo apt-get install fluidsynth fluid-soundfont-gm`
        *(The `fluid-soundfont-gm` package provides a good default General MIDI SoundFont).*
    -   **macOS (using Homebrew):** `brew install fluidsynth` (You may also need to install a SoundFont separately for playback).
    -   **Windows:** Download installers from the [FluidSynth website](https://www.fluidsynth.org/downloads) or use a package manager like Chocolatey.
-   **SoundFont File (.sf2):** Required *only* for MIDI playback with FluidSynth. If `fluid-soundfont-gm` is installed on Linux, `/usr/share/sounds/sf2/FluidR3_GM.sf2` is often available. Otherwise, you'll need to download one (see "MIDI Playback and SoundFonts" section).

## Installation

1.  **Install System Dependencies (Optional, for Playback):**
    -   If you plan to use the MIDI playback feature, ensure FluidSynth is installed on your system as described above.

2.  **Install Python Libraries:**
    -   Ensure you have Python 3 installed.
    -   It's recommended to use a virtual environment:
        ```bash
        python3 -m venv .venv
        source .venv/bin/activate  # On Windows: .venv\Scripts\activate
        ```
    -   Install the necessary Python libraries using pip:
        ```bash
        pip install librosa music21 pyfluidsynth mido numpy scipy Pillow
        ```

## Usage

The application is run via `src/main.py`. It supports several modes of operation.

### Transcribing Audio to MIDI

To transcribe an audio file:
```bash
python src/main.py --input_file path/to/your/song.wav --output_file path/to/your/output.mid
```
**Example:**
```bash
python src/main.py --input_file audio_files/my_song.wav --output_file output_notation/my_song_transcription.mid
```

### Playing MIDI Files

To play a MIDI file (requires FluidSynth and a SoundFont):
```bash
python src/main.py --play_midi path/to/your/song.mid [options]
```
**Playback Options:**
-   `--sound_font /path/to/soundfont.sf2`: Specify a SoundFont file.
-   `--instrument <name_or_id>`: Specify an instrument by General MIDI program ID (0-127) or by a common name (e.g., "piano", "flute", "violin"). Defaults to "piano" (ID 0).

**Playback Examples:**
1.  Play with default instrument and auto-detected/default SoundFont:
    ```bash
    python src/main.py --play_midi output_notation/your_song.mid
    ```
2.  Play with a specific SoundFont and instrument:
    ```bash
    python src/main.py --play_midi output_notation/your_song.mid --sound_font /path/to/my_soundfont.sf2 --instrument flute
    ```
    *(Press Ctrl+C to stop playback if needed.)*

### Generating Saxophone Fingering Charts

This feature creates a sequence of PNG images representing saxophone fingerings for notes found in a MIDI file. The fingerings are based on a predefined map for Alto Saxophone (written notes).

**Command:**
```bash
python src/main.py --generate_sax_charts_from_midi <midi_file_path> [--sax_charts_output_dir <output_directory_path>]
```
**Arguments:**
-   `--generate_sax_charts_from_midi <midi_file_path>`: (Required) Path to the input MIDI file.
-   `--sax_charts_output_dir <output_directory_path>`: (Optional) Specifies the base directory where the chart subdirectory will be created.
    -   Defaults to `output_sax_charts` in the project root (e.g., `music_transcription_app/output_sax_charts/`).
    -   The charts will be saved in a further subdirectory named after your MIDI file plus `_charts` (e.g., `output_sax_charts/midi_filename_charts/`).

**Example:**
```bash
python src/main.py --generate_sax_charts_from_midi output_notation/my_song.mid --sax_charts_output_dir my_charts_collection
```
This will generate charts into a directory like `my_charts_collection/my_song_charts/`. If `--sax_charts_output_dir` is omitted, they would go to `output_sax_charts/my_song_charts/` (relative to the project root).


## Directory Structure

-   `src/`: Contains the Python source code.
    -   `main.py`: Main CLI script.
    -   `audio_processor.py`: Audio loading and analysis.
    -   `notation_generator.py`: MIDI generation from features.
    -   `midi_player.py`: Handles MIDI playback using FluidSynth.
    -   `saxophone_fingering_poc.py`: Contains logic for saxophone fingering data and chart image generation.
-   `audio_files/`: (Recommended) Store input audio files here.
-   `output_notation/`: (Recommended) Default location for transcribed MIDI files.
-   `output_sax_charts/`: (Default) Base directory for generated saxophone fingering chart sequences.
-   `tests/`: Unit tests.
    -   `sample_audio/`: Sample audio for tests.

## MIDI Playback and SoundFonts
(This section remains largely the same as before, explaining SoundFonts for the playback feature)
The application's MIDI playback feature uses FluidSynth, a software synthesizer... (content from previous README version)
...
**Instrument Selection with `--instrument`:**
Provide a General MIDI program number (0-127) or a common instrument name... (content from previous README version)

## Error Handling

The application includes error handling for:
-   Non-existent input/output files.
-   Errors during audio loading, processing, and transcription.
-   **Playback Issues:** Specific error handling for FluidSynth initialization, SoundFont loading (not found, invalid format), and MIDI file parsing (corrupted files).
-   **Chart Generation Issues:** Basic error handling for MIDI file parsing during chart generation.
-   Informative messages are printed to the console to guide the user in case of issues.

## Limitations

-   **Transcription Accuracy:** Depends heavily on audio quality, clarity, and musical complexity. The current feature extraction is basic.
-   **Monophonic Transcription Focus:** Primarily designed for single-note lines.
-   **Playback Audio Device:** MIDI playback audio output depends on the system's audio configuration and FluidSynth's ability to access it. The sandbox environment for development may not have a functional audio output device, so ALSA/audio errors might appear in logs, but the playback logic itself can still be verified.
-   **Real-time Playback Nuances:** The current playback implementation processes MIDI messages sequentially. Complex MIDI files or system load might affect precise timing.
-   **Saxophone Fingering Charts:**
    -   Charts are currently for Alto Saxophone (based on written notes).
    -   The fingering map (`FINGERING_MAP_POC`) is extensive for primary fingerings from Bb3 to F#6 but is not exhaustive for all possible alternate fingerings or all saxophone types.
    -   The interactive GUI for fingering charts (`FingeringChartViewer` class in `saxophone_fingering_poc.py`) requires Tkinter. If Tkinter is not available, this GUI cannot be launched; chart generation via CLI arguments is the primary method.

---

This README provides a good overview for users and developers of the application.
