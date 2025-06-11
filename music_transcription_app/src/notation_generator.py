from music21 import stream, note, tempo, meter, environment
import numpy as np

# Set up an environment for music21. This might be needed in some environments
# if external software like MuseScore is not found, though for MIDI writing it's usually fine.
try:
    env = environment.UserSettings()
    # env.delete() # Uncomment if you need to reset settings
    # env.create() # Uncomment if you need to create settings
    # For many systems, music21 will work out-of-the-box for MIDI.
    # If specific external programs are needed for other formats, their paths can be set here.
    # For example: env['musicxmlPath'] = '/usr/bin/musescore3'
    # env['lilypondPath'] = '/usr/bin/lilypond'
    pass # Keep it minimal for now
except Exception as e:
    print(f"Music21 environment user settings warning: {e}")


def create_notation(audio_features, output_file_path):
    """
    Generates a MIDI music notation file from audio features.

    Args:
        audio_features (tuple): A tuple containing:
            - pitch_track (list or np.ndarray): A list of MIDI pitch values (or frequencies to be converted).
                                                Assumes 0 or negative values are rests.
            - beat_frames (np.ndarray): Frame indices of detected beats.
                                        Used here to estimate note durations.
                                        (This is a simplification; actual beat-to-duration
                                         logic can be much more complex).
        output_file_path (str): The path to save the generated MIDI file.

    Returns:
        bool: True if notation was successfully created and saved, False otherwise.
    """
    print(f"Starting notation generation for output file: {output_file_path}")
    try:
        pitch_track, beat_frames = audio_features

        if pitch_track is None or not hasattr(pitch_track, '__len__') or \
           beat_frames is None or not hasattr(beat_frames, '__len__'):
            print("Error: Audio features are None or not list-like.")
            return False

        if len(pitch_track) == 0:
            print("Warning: Pitch track is empty. Generating a score with only rests or nothing.")
            # Depending on desired behavior, you might still generate a file with rests or just return.

        if len(beat_frames) < 2:
            print("Error: Insufficient beat information (need at least 2 beats to form segments). Cannot generate notation.")
            return False

        score = stream.Score()
        part = stream.Part()
        part.append(meter.TimeSignature('4/4')) # Default time signature
        # Optionally add tempo information if available from audio_features
        # e.g., if tempo was part of audio_features: part.append(tempo.MetronomeMark(number=extracted_tempo))

        print("Creating notes from features...")
        # This logic remains highly simplified for demonstration.
        # A robust implementation would involve more sophisticated pitch-to-note conversion,
        # quantization, duration calculation, and handling of rests.

        last_beat_frame_idx = 0
        # Ensure pitch_track indices align with beat_frames if they are from different analyses
        # For this example, assume beat_frames are indices directly into pitch_track segments

        for i in range(1, len(beat_frames)): # Iterate through beat segments
            start_frame = beat_frames[last_beat_frame_idx]
            end_frame = beat_frames[i]

            # Ensure indices are integers
            start_frame = int(start_frame)
            end_frame = int(end_frame)

            # Handle cases where end_frame might be beyond pitch_track length due to beat detection at the very end
            if start_frame >= len(pitch_track):
                # If the start of the segment is already past the pitch data, add a rest
                print(f"Beat segment starts past pitch data (frame {start_frame}). Adding rest.")
                r = note.Rest()
                r.duration.quarterLength = 1.0 # Default duration
                part.append(r)
                last_beat_frame_idx = i
                continue

            # Ensure end_frame does not exceed pitch_track length for slicing
            actual_end_frame = min(end_frame, len(pitch_track))

            pitch_segment_values = [p for p in pitch_track[start_frame:actual_end_frame] if p > 0]

            duration_in_quarter_notes = 1.0 # Default: each beat segment is a quarter note. Needs real calculation.

            if pitch_segment_values:
                avg_pitch_freq = np.mean(pitch_segment_values)
                if avg_pitch_freq > 0:
                    n = note.Note()
                    n.pitch.frequency = avg_pitch_freq
                    n.duration.quarterLength = duration_in_quarter_notes
                    part.append(n)
                    # print(f"Added Note: Pitch {avg_pitch_freq:.2f} Hz, Duration {duration_in_quarter_notes} QL")
                else:
                    r = note.Rest()
                    r.duration.quarterLength = duration_in_quarter_notes
                    part.append(r)
                    # print(f"Added Rest (zero avg pitch), Duration {duration_in_quarter_notes} QL")
            else:
                r = note.Rest()
                r.duration.quarterLength = duration_in_quarter_notes
                part.append(r)
                # print(f"Added Rest (no pitch in segment), Duration {duration_in_quarter_notes} QL")

            last_beat_frame_idx = i

        if not part.notesAndRests:
            print("Warning: No notes or rests were added to the score. Output might be empty or invalid.")

        # Make measures if not already done by a more sophisticated process
        if not part.hasMeasures() and part.notesAndRests:
            print("Making measures...")
            part.makeMeasures(inPlace=True)

        score.append(part)
        print("Score construction complete.")

        print(f"Writing score to MIDI file: {output_file_path}...")
        score.write('midi', fp=output_file_path)
        print(f"Notation successfully saved to {output_file_path}")
        return True

    except (music21.Music21Exception, music21.lily.LilypondException) as e: # Catch specific music21 errors
        print(f"Music21 error during notation generation or saving: {e}")
        return False
    except FileNotFoundError: # Should not happen if output_dir is created by main.py, but good practice
        print(f"Error: Output file path or directory not found: {output_file_path}")
        return False
    except Exception as e:
        print(f"An unexpected error occurred during notation generation or saving to {output_file_path}: {e}")
        return False

if __name__ == '__main__':
    print("\n--- Running notation_generator.py direct test ---")

    # Dummy features:
    # More robust dummy features for testing edge cases
    dummy_pitches_ok = [261.63]*5 + [293.66]*5 + [329.63]*5 + [0]*5 + [261.63]*5 # 25 frames
    dummy_beats_ok = np.array([0, 5, 10, 15, 20, 24]) # ensure last beat frame <= len(pitches)

    dummy_features_ok = (dummy_pitches_ok, dummy_beats_ok)

    # Test case 1: Valid features
    print("\nTest Case 1: Valid features")
    output_path_ok = "../output_notation/notation_gen_test_ok.mid"
    os.makedirs(os.path.dirname(output_path_ok), exist_ok=True)
    success_ok = create_notation(dummy_features_ok, output_path_ok)
    if success_ok:
        print(f"Test Case 1 PASSED. MIDI saved to {output_path_ok}")
    else:
        print(f"Test Case 1 FAILED.")

    # Test case 2: Empty pitch track
    print("\nTest Case 2: Empty pitch track")
    dummy_features_empty_pitch = ([], dummy_beats_ok)
    output_path_empty_pitch = "../output_notation/notation_gen_test_empty_pitch.mid"
    success_empty_pitch = create_notation(dummy_features_empty_pitch, output_path_empty_pitch)
    if not success_empty_pitch: # Expect failure or specific handling
        print(f"Test Case 2 PASSED (handled empty pitch track as expected).")
    else:
        print(f"Test Case 2 FAILED (or generated unexpected output for empty pitch).")
        if os.path.exists(output_path_empty_pitch): os.remove(output_path_empty_pitch)


    # Test case 3: Too few beats
    print("\nTest Case 3: Too few beats")
    dummy_features_few_beats = (dummy_pitches_ok, np.array([0])) # Only one beat
    output_path_few_beats = "../output_notation/notation_gen_test_few_beats.mid"
    success_few_beats = create_notation(dummy_features_few_beats, output_path_few_beats)
    if not success_few_beats:
        print(f"Test Case 3 PASSED (handled insufficient beats as expected).")
    else:
        print(f"Test Case 3 FAILED (or generated unexpected output for few beats).")
        if os.path.exists(output_path_few_beats): os.remove(output_path_few_beats)

    # Test case 4: None features
    print("\nTest Case 4: None features")
    output_path_none_features = "../output_notation/notation_gen_test_none_features.mid"
    success_none_features = create_notation((None, None), output_path_none_features)
    if not success_none_features:
        print(f"Test Case 4 PASSED (handled None features as expected).")
    else:
        print(f"Test Case 4 FAILED.")
        if os.path.exists(output_path_none_features): os.remove(output_path_none_features)

    print("\n--- End of notation_generator.py direct test ---\n")
