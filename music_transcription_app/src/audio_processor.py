import librosa

def load_and_analyze_audio(file_path):
    """
    Loads an audio file, extracts pitch and rhythm features.

    Args:
        file_path (str): The path to the audio file.

    Returns:
        tuple: A tuple containing:
            - pitches (numpy.ndarray): Estimated pitch for each frame.
            - beat_frames (numpy.ndarray): Frame indices of detected beats.
        Returns (None, None) if an error occurs.
    """
    try:
        # Load the audio file
        print(f"Loading audio file: {file_path}...")
        y, sr = librosa.load(file_path)
        print("Audio file loaded successfully.")

        # Extract pitch
        print("Extracting pitch features...")
        # piptrack returns pitches and magnitudes
        pitches, magnitudes = librosa.piptrack(y=y, sr=sr)
        # Select the pitch with the highest magnitude for each frame
        # This is a simplified approach; more sophisticated methods exist
        pitch_track = []
        if pitches.shape[1] > 0: # Check if any pitch data was extracted
            for t in range(pitches.shape[1]):
                index = magnitudes[:, t].argmax()
                pitch_val = pitches[index, t]
                # Filter out zero pitches if they represent silence or unvoiced parts
                if pitch_val > 0:
                    pitch_track.append(pitch_val)
        print(f"Pitch extraction complete. Found {len(pitch_track)} pitch points.")

        # Extract rhythm
        print("Extracting rhythm features (beats)...")
        tempo, beat_frames = librosa.beat.beat_track(y=y, sr=sr)
        print(f"Rhythm extraction complete. Detected {len(beat_frames)} beats at tempo: {tempo:.2f} BPM.")

        return pitch_track, beat_frames

    except FileNotFoundError:
        print(f"Error: Audio file not found at {file_path}.")
        return None, None
    except librosa.LibrosaError as e: # More specific librosa errors
        print(f"Librosa error processing audio file {file_path}: {e}")
        return None, None
    except Exception as e:
        print(f"An unexpected error occurred while processing audio file {file_path}: {e}")
        return None, None

if __name__ == '__main__':
    # This is an example of how to use the function
    # Create a dummy audio file for testing (replace with a real audio file)
    # For a real test, you would need an actual audio file.
    # This example will likely fail without a real audio file,
    # or produce minimal output if the dummy file is empty.
    print("\n--- Running audio_processor.py direct test ---")

    dummy_audio_dir = "../audio_files"
    dummy_audio_filename = "test_audio_processor.wav"
    example_file_path = os.path.join(dummy_audio_dir, dummy_audio_filename)

    # Ensure directory exists
    if not os.path.exists(dummy_audio_dir):
        os.makedirs(dummy_audio_dir)
        print(f"Created directory: {dummy_audio_dir}")

    # Create a dummy empty file for testing the error handling
    try:
        with open(example_file_path, 'w') as f:
            # An empty file is not a valid audio file for librosa
            pass
        print(f"Created dummy empty audio file for testing: {example_file_path}")
    except IOError as e:
        print(f"Could not create dummy file: {e}")
        # Exit if dummy file can't be created, as test depends on it
        exit()

    print(f"Attempting to process dummy file: {example_file_path}")
    pitches, beats = load_and_analyze_audio(example_file_path)

    if pitches is not None and beats is not None:
        if pitches and beats.any(): # Check if features are non-empty
             print(f"Extracted {len(pitches)} pitch points.")
             print(f"Detected {len(beats)} beats.")
        else:
            print("Audio processing completed, but no significant features were extracted (as expected for an empty/silent file).")
    else:
        print("Failed to extract features (as expected for an empty/problematic file).")

    # Clean up the dummy file
    try:
        if os.path.exists(example_file_path):
            os.remove(example_file_path)
            print(f"Removed dummy audio file: {example_file_path}")
    except Exception as e: # Catch any exception during removal
        print(f"Error removing dummy audio file {example_file_path}: {e}")

    print("--- End of audio_processor.py direct test ---\n")
