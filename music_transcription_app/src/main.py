import argparse
import os
from audio_processor import load_and_analyze_audio
from notation_generator import create_notation
# midi_player, GENERAL_MIDI_INSTRUMENTS, MidiPlayerError are imported conditionally for playback mode
# generate_charts_from_midi is imported conditionally for chart generation mode

def main():
    parser = argparse.ArgumentParser(
        description="A command-line application to transcribe audio files to MIDI and play MIDI files.",
        formatter_class=argparse.RawTextHelpFormatter
    )

    transcription_group = parser.add_argument_group("Transcription Options")
    transcription_group.add_argument("--input_file", type=str, metavar="AUDIO_FILE",
                                     help="Path to the input audio file for transcription (e.g., WAV, MP3).")
    transcription_group.add_argument("--output_file", type=str, metavar="OUTPUT_MIDI",
                                     help="Path to save the generated MIDI notation file (e.g., output.mid).")

    playback_group = parser.add_argument_group("Playback Options")
    playback_group.add_argument("--play_midi", type=str, metavar="PLAY_MIDI_FILE",
                                help="Path to a MIDI file to play.")
    playback_group.add_argument("--sound_font", type=str, metavar="SOUNDFONT_SF2", default=None,
                                help="Path to a SoundFont (.sf2) file for MIDI playback.\n"
                                     "If not provided, attempts to use a system default SoundFont.")
    playback_group.add_argument("--instrument", default="0", metavar="ID_OR_NAME",
                                help="MIDI instrument ID (0-127) or common name (e.g., 'piano', 'flute')\n"
                                     "to use for playback (default: 0, Acoustic Grand Piano).")

    # Group for Saxophone Fingering Chart Generation
    sax_chart_group = parser.add_argument_group("Saxophone Fingering Chart Options")
    sax_chart_group.add_argument("--generate_sax_charts_from_midi", type=str, metavar="MIDI_FILE_FOR_CHARTS",
                                 help="Path to a MIDI file to generate a sequence of saxophone fingering charts.")
    sax_chart_group.add_argument("--sax_charts_output_dir", type=str, metavar="OUTPUT_DIR_BASE",
                                 default="output_sax_charts", # Default base directory
                                 help="Base directory where chart subdirectory (named after MIDI file) will be created.\n"
                                      "Defaults to 'output_sax_charts' in the project root.")


    args = parser.parse_args()

    # Determine current script's parent directory to correctly path default output dirs
    # Assuming main.py is in 'src/', project_root is one level up.
    project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

    if args.play_midi:
        # --- MIDI Playback Mode ---
        print("--- MIDI Playback Mode ---")
        if not os.path.exists(args.play_midi):
            # This specific FileNotFoundError is for the MIDI file itself, not related to MidiPlayerError yet.
            print(f"Playback Error: MIDI file for playback not found: {args.play_midi}")
            return

        player = None
        try:
            from midi_player import MidiPlayer, GENERAL_MIDI_INSTRUMENTS, MidiPlayerError

            instrument_id_to_play = 0
            instrument_display_name = args.instrument

            try:
                instrument_val = int(args.instrument)
                if 0 <= instrument_val <= 127:
                    instrument_id_to_play = instrument_val
                    for name, id_val in GENERAL_MIDI_INSTRUMENTS.items():
                        if id_val == instrument_id_to_play:
                            instrument_display_name = f"{name.title()} (ID: {instrument_id_to_play})"
                            break
                else:
                    print(f"Playback Error: Instrument ID '{args.instrument}' is out of range. Must be 0-127.")
                    return
            except ValueError:
                instrument_name_lower = args.instrument.lower()
                if instrument_name_lower in GENERAL_MIDI_INSTRUMENTS:
                    instrument_id_to_play = GENERAL_MIDI_INSTRUMENTS[instrument_name_lower]
                    instrument_display_name = f"{args.instrument.title()} (ID: {instrument_id_to_play})"
                else:
                    print(f"Playback Error: Instrument name '{args.instrument}' not recognized.")
                    return

            sound_font_to_use_display = args.sound_font if args.sound_font else "system default"

            print(f"\nAttempting to play '{os.path.basename(args.play_midi)}' "
                  f"using instrument '{instrument_display_name}' "
                  f"with SoundFont '{sound_font_to_use_display}'...")

            player = MidiPlayer(sound_font_path=args.sound_font)

            if player.fs:
                print("Playing now... (Press Ctrl+C to stop)")
                playback_successful = player.play_midi_file(args.play_midi, instrument_id=instrument_id_to_play)
                if playback_successful:
                    print("Playback finished.")
                else:
                    print("Playback completed, but may have encountered issues (see messages above).")
            else:
                print("Playback Error: MidiPlayer could not be initialized (player.fs is None after constructor).")

        except KeyboardInterrupt:
            print("\nPlayback stopped by user (Ctrl+C).")
        except ImportError as e:
            print(f"Playback Error: Could not import MidiPlayer components. Details: {e}")
            print("Ensure FluidSynth and pyfluidsynth are correctly installed.")
        except MidiPlayerError as e:
            print(f"Playback Error: {e}")
        # FileNotFoundError for the MIDI file itself is caught by the initial os.path.exists check.
        # FileNotFoundError related to SoundFonts is caught by MidiPlayer and re-raised as MidiPlayerError.
        except Exception as e:
            print(f"An unexpected error occurred during MIDI playback: {e}")
        finally:
            print("Playback session ended.")

    elif args.generate_sax_charts_from_midi:
        # --- Saxophone Fingering Chart Generation Mode ---
        print("--- Saxophone Fingering Chart Generation Mode ---")
        midi_file_for_charts = args.generate_sax_charts_from_midi

        # Adjust relative path for output dir to be from project root
        charts_output_base = args.sax_charts_output_dir
        if not os.path.isabs(charts_output_base):
            charts_output_base = os.path.join(project_root, charts_output_base)

        if not os.path.exists(midi_file_for_charts):
            print(f"Chart Generation Error: MIDI file not found: {midi_file_for_charts}")
            return

        try:
            from saxophone_fingering_poc import generate_charts_from_midi
            print(f"Generating charts for MIDI: {midi_file_for_charts}")
            print(f"Outputting to base directory: {charts_output_base}")

            # Ensure the base output directory exists before calling the function
            # (though generate_charts_from_midi also creates its specific subdir)
            os.makedirs(charts_output_base, exist_ok=True)

            result_path = generate_charts_from_midi(midi_file_for_charts, output_dir_base=charts_output_base)
            if result_path:
                print(f"Chart generation successful. Charts saved in: {result_path}")
            else:
                print("Chart generation may have encountered issues (see messages above).")

        except ImportError:
            print("Chart Generation Error: Could not import 'generate_charts_from_midi' from 'saxophone_fingering_poc.py'.")
        except Exception as e:
            print(f"An unexpected error occurred during chart generation: {e}")

    elif args.input_file and args.output_file:
        # --- Music Transcription Mode ---
        print("--- Music Transcription Mode ---")
        input_file_path = args.input_file
        output_file_path = args.output_file

        print(f"Input audio file: {input_file_path}")
        print(f"Output MIDI file: {output_file_path}")

        if not os.path.exists(input_file_path):
            print(f"\nError: Input audio file not found at '{input_file_path}'. Please check the path.")
            return

        output_dir = os.path.dirname(output_file_path)
        if not output_dir:
            output_dir = "."

        if not os.path.exists(output_dir):
            try:
                print(f"Output directory '{output_dir}' not found. Creating it...")
                os.makedirs(output_dir)
                print(f"Successfully created output directory: {output_dir}")
            except OSError as e:
                print(f"\nError: Could not create output directory '{output_dir}': {e}")
                return

        print(f"\nStarting transcription process for: {os.path.basename(input_file_path)}...")
        audio_features = None
        try:
            print("\nStep 1: Loading and Analyzing Audio...")
            print("-" * 30)
            audio_features = load_and_analyze_audio(input_file_path)

            if audio_features is None or (audio_features[0] is None and audio_features[1] is None) or \
               (not audio_features[0] and (audio_features[1] is None or not audio_features[1].any())):
                print("Audio analysis completed, but no significant features were extracted.")
                print("This might happen with silent audio or unsupported content.")
                print("Exiting: Cannot proceed to notation generation without features.")
                return

            print("-" * 30)
            print("Audio analysis successful.")
            if audio_features[0] is not None:
                 print(f"  - Extracted pitch track length: {len(audio_features[0])}")
            if audio_features[1] is not None:
                 print(f"  - Detected beats: {len(audio_features[1])}")

        except Exception as e:
            print(f"\nError during audio processing: {e}")
            print("Exiting: Audio processing failed.")
            return

        try:
            print("\nStep 2: Generating Music Notation...")
            print("-" * 30)
            success = create_notation(audio_features, output_file_path)
            print("-" * 30)

            if success:
                print(f"\nTranscription complete! 🎉")
                print(f"Music notation successfully generated and saved to: {output_file_path}")
            else:
                print(f"\nNotation generation failed. Please check logs above for details.")
                print(f"Output file may not have been created or may be incomplete: {output_file_path}")

        except Exception as e:
            print(f"\nError during notation generation: {e}")
            print("Exiting: Notation generation failed.")
    else:
        parser.print_help()

if __name__ == "__main__":
    main()
