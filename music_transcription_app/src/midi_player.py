import fluidsynth
import mido
import time
import os

class MidiPlayerError(Exception):
    """Custom exception for errors related to MidiPlayer."""
    pass

# General MIDI Instrument names to program numbers
GENERAL_MIDI_INSTRUMENTS = {
    "piano": 0, "acoustic grand piano": 0,
    "bright acoustic piano": 1, "electric grand piano": 2, "honky-tonk piano": 3,
    "electric piano 1": 4, "rhodes piano": 4, "electric piano 2": 5, "chorus electric piano": 5,
    "harpsichord": 6, "clavi": 7, "clavinet": 7, "celesta": 8, "glockenspiel": 9,
    "music box": 10, "vibraphone": 11, "marimba": 12, "xylophone": 13, "tubular bells": 14,
    "dulcimer": 15, "drawbar organ": 16, "hammond organ": 16, "percussive organ": 17,
    "rock organ": 18, "church organ": 19, "reed organ": 20, "accordion": 21,
    "harmonica": 22, "tango accordion": 23, "acoustic guitar nylon": 24, "classical guitar": 24,
    "acoustic guitar steel": 25, "steel string guitar": 25, "electric guitar jazz": 26, "jazz guitar": 26,
    "electric guitar clean": 27, "clean electric guitar": 27, "electric guitar muted": 28, "muted electric guitar": 28,
    "overdriven guitar": 29, "distortion guitar": 30, "guitar harmonics": 31,
    "acoustic bass": 32, "electric bass finger": 33, "finger bass": 33, "electric bass pick": 34, "pick bass": 34,
    "fretless bass": 35, "slap bass 1": 36, "slap bass 2": 37, "synth bass 1": 38, "synth bass 2": 39,
    "violin": 40, "viola": 41, "cello": 42, "contrabass": 43, "double bass": 43,
    "tremolo strings": 44, "pizzicato strings": 45, "orchestral harp": 46, "harp": 46, "timpani": 47,
    "string ensemble 1": 48, "strings": 48, "string ensemble 2": 49, "slow strings": 49,
    "synth strings 1": 50, "synth strings 2": 51, "choir aahs": 52, "voice oohs": 53,
    "synth voice": 54, "orchestra hit": 55, "trumpet": 56, "trombone": 57, "tuba": 58,
    "muted trumpet": 59, "french horn": 60, "horn": 60, "brass section": 61, "brass": 61,
    "synth brass 1": 62, "synth brass 2": 63, "soprano sax": 64, "alto sax": 65,
    "tenor sax": 66, "baritone sax": 67, "oboe": 68, "english horn": 69, "bassoon": 70,
    "clarinet": 71, "piccolo": 72, "flute": 73, "recorder": 74, "pan flute": 75,
    "blown bottle": 76, "shakuhachi": 77, "whistle": 78, "ocarina": 79,
    "lead 1 square": 80, "square wave": 80, "lead 2 sawtooth": 81, "sawtooth wave": 81,
    "lead 3 calliope": 82, "lead 4 chiff": 83, "lead 5 charang": 84, "lead 6 voice": 85, "solo vox": 85,
    "lead 7 fifths": 86, "lead 8 bass lead": 87, "bass and lead": 87,
    "pad 1 new age": 88, "new age pad": 88, "pad 2 warm": 89, "warm pad": 89, "pad 3 polysynth": 90,
    "pad 4 choir": 91, "choir pad": 91, "pad 5 bowed": 92, "bowed pad": 92,
    "pad 6 metallic": 93, "metallic pad": 93, "pad 7 halo": 94, "halo pad": 94, "pad 8 sweep": 95, "sweep pad": 95,
    "fx 1 rain": 96, "fx 2 soundtrack": 97, "fx 3 crystal": 98, "fx 4 atmosphere": 99,
    "fx 5 brightness": 100, "fx 6 goblins": 101, "fx 7 echoes": 102, "fx 8 sci-fi": 103, "scifi": 103,
    "sitar": 104, "banjo": 105, "shamisen": 106, "koto": 107, "kalimba": 108, "bag pipe": 109,
    "fiddle": 110, "shanai": 111, "tinkle bell": 112, "agogo": 113, "steel drums": 114,
    "woodblock": 115, "taiko drum": 116, "melodic tom": 117, "synth drum": 118, "reverse cymbal": 119,
    "guitar fret noise": 120, "breath noise": 121, "seashore": 122, "bird tweet": 123,
    "telephone ring": 124, "helicopter": 125, "applause": 126, "gunshot": 127,
}

class MidiPlayer:
    _DEFAULT_SF_PATHS = ["/usr/share/sounds/sf2/FluidR3_GM.sf2"]

    def __init__(self, sound_font_path=None):
        self.fs = None
        self.sfid = None

        try:
            self.fs = fluidsynth.Synth()
            print("FluidSynth synthesizer core initialized.")
        except NameError: # fluidsynth module (pyfluidsynth) not found
            raise MidiPlayerError("pyfluidsynth library not found. Please ensure it is installed.")
        except Exception as e: # Catch any other error from Synth() creation (e.g. C library init failure)
            # This can be fluidsynth.FluidError if that's what the C binding raises, or other generic exceptions.
            raise MidiPlayerError(f"Failed to initialize FluidSynth synthesizer: {e}. Ensure FluidSynth system library is installed and configured correctly.")

        try:
            if sound_font_path:
                if not os.path.exists(sound_font_path):
                    raise FileNotFoundError(f"Specified SoundFont file not found: {sound_font_path}")
                self.sfid = self.fs.sfload(sound_font_path)
                if self.sfid == fluidsynth.FLUID_FAILED:
                    raise MidiPlayerError(f"Failed to load SoundFont: '{sound_font_path}'. It might be an invalid format or corrupted.")
                print(f"SoundFont '{sound_font_path}' loaded successfully (ID: {self.sfid}).")
            else:
                loaded_default = False
                for path in self._DEFAULT_SF_PATHS:
                    if os.path.exists(path):
                        self.sfid = self.fs.sfload(path)
                        if self.sfid != fluidsynth.FLUID_FAILED:
                            print(f"Loaded default SoundFont '{path}' successfully (ID: {self.sfid}).")
                            loaded_default = True
                            break
                        else:
                            print(f"Warning: Found default SoundFont at '{path}' but failed to load it (it might be invalid).")

                if not loaded_default: # Check after loop
                    self.sfid = None
                    error_message = (
                        "No SoundFont loaded. A SoundFont (.sf2) is required.\n"
                        "Specify one with --sound_font or ensure a valid default is at a known path (e.g., /usr/share/sounds/sf2/FluidR3_GM.sf2).\n"
                        "See README for details on obtaining SoundFonts."
                    )
                    raise MidiPlayerError(error_message)

            self.fs.start() # Start the audio driver
            print("FluidSynth audio driver started successfully.")

        except FileNotFoundError as e: # For user-specified sound_font_path not found
            if self.fs: self.fs.delete()
            self.fs = None; self.sfid = None
            raise MidiPlayerError(str(e))
        except MidiPlayerError: # If no default found and loaded, or sfload failed for specified
             if self.fs: self.fs.delete()
             self.fs = None; self.sfid = None
             raise
        except Exception as e: # Catch other errors like C-level FluidError from sfload/start
            if self.fs: self.fs.delete()
            self.fs = None; self.sfid = None
            # Attempt to catch fluidsynth.FluidError specifically if possible, otherwise generic Exception
            if 'fluidsynth.FluidError' in str(type(e)): # Heuristic check if it's a FluidError from the C lib
                 raise MidiPlayerError(f"FluidSynth runtime error during setup (sfload/start): {e}.")
            else:
                 raise MidiPlayerError(f"An unexpected error occurred during MidiPlayer setup: {e}")

    def play_midi_file(self, midi_file_path, instrument_id=0):
        if not self.fs or self.sfid is None:
            raise MidiPlayerError("FluidSynth not properly initialized or no SoundFont loaded. Cannot play MIDI.")

        if not os.path.exists(midi_file_path):
            raise MidiPlayerError(f"MIDI file not found: {midi_file_path}")

        try:
            mid = mido.MidiFile(midi_file_path)
            print(f"\nSuccessfully parsed MIDI file: {os.path.basename(midi_file_path)}")
            total_messages = sum(len(track) for track in mid.tracks)
            print(f"Total messages: {total_messages}. Approx. duration: {mid.length:.2f}s.")
        except (IOError, EOFError, ValueError, mido.KeySignatureError) as e:
            raise MidiPlayerError(f"Error parsing MIDI file '{midi_file_path}': {e}. The file may be corrupt or not a valid MIDI.")
        except Exception as e:
            raise MidiPlayerError(f"An unexpected error occurred while opening/parsing MIDI file '{midi_file_path}': {e}")

        try:
            print(f"Setting instrument for playback: Program {instrument_id} on Channel 0.")
            self.fs.program_select(0, self.sfid, 0, instrument_id)

            print("Processing MIDI messages for playback...")
            for msg in mid.play():
                if msg.type == 'note_on':
                    if msg.velocity > 0:
                        self.fs.noteon(msg.channel, msg.note, msg.velocity)
                    else:
                        self.fs.noteoff(msg.channel, msg.note)
                elif msg.type == 'note_off':
                    self.fs.noteoff(msg.channel, msg.note)
                elif msg.type == 'program_change':
                    self.fs.program_select(msg.channel, self.sfid, 0, msg.program)
                    if msg.channel == 0 and msg.program != instrument_id:
                        print(f"Playback Note: MIDI file changed instrument on Channel 0 to Program {msg.program} (user selected {instrument_id}).")
                    elif msg.channel != 0:
                         print(f"Playback Note: MIDI file set instrument on Channel {msg.channel} to Program {msg.program}.")

            time.sleep(0.5)
            print("\nFinished sending all MIDI messages to synthesizer.")
            return True
        except Exception as e: # Catching generic Exception here, could be fluidsynth.FluidError
            raise MidiPlayerError(f"FluidSynth error or other exception during playback: {e}.")

    def __del__(self):
        if self.fs:
            print("Shutting down FluidSynth synthesizer...")
            try:
                self.fs.delete()
                print("FluidSynth synthesizer shut down.")
            except Exception as e:
                print(f"Error during FluidSynth shutdown: {e}")
            self.fs = None

if __name__ == '__main__':
    print("--- Basic MidiPlayer Test (with enhanced error handling) ---")
    dummy_midi_path = "dummy_test_player.mid"
    player = None

    try:
        mid = mido.MidiFile()
        track = mido.MidiTrack()
        mid.tracks.append(track)
        track.append(mido.Message('program_change', program=0, time=0))
        track.append(mido.Message('note_on', note=60, velocity=64, time=int(mid.ticks_per_beat * 0.1))) # Short delay
        track.append(mido.Message('note_off', note=60, velocity=64, time=int(mid.ticks_per_beat * 0.2)))
        mid.save(dummy_midi_path)
        print(f"Created dummy MIDI file: {dummy_midi_path}")

        print("\nTest 1: Playback with default SoundFont...")
        try:
            player = MidiPlayer()
            if player.fs:
                 player.play_midi_file(dummy_midi_path, instrument_id=0)
        except MidiPlayerError as e:
            print(f"MidiPlayerError (Test 1 - default SF): {e}")
        except Exception as e: # Catch any other unexpected error
            print(f"Unexpected Error (Test 1 - default SF): {e}")
        finally:
            if player: del player; player = None

        print("\nTest 2: Playback with non-existent SoundFont (user-specified)...")
        try:
            player = MidiPlayer(sound_font_path="/tmp/non_existent_soundfont.sf2")
            # This line should not be reached if constructor fails as expected
            if player.fs: player.play_midi_file(dummy_midi_path)
        except MidiPlayerError as e:
            print(f"Caught expected MidiPlayerError (Test 2 - non-existent SF): {e}")
        finally:
            if player: del player; player = None

        print("\nTest 3: Playback with invalid (e.g. empty text file) SoundFont file...")
        invalid_sf_path = "invalid_soundfont.txt" # Using .txt to make it clear it's not an sf2
        with open(invalid_sf_path, 'w') as f: f.write("this is not a soundfont file")
        try:
            player = MidiPlayer(sound_font_path=invalid_sf_path)
            if player.fs: player.play_midi_file(dummy_midi_path)
        except MidiPlayerError as e:
            print(f"Caught expected MidiPlayerError (Test 3 - invalid SF): {e}")
        finally:
            if os.path.exists(invalid_sf_path): os.remove(invalid_sf_path)
            if player: del player; player = None

        print("\nTest 4: Playback with non-existent MIDI file...")
        try:
            player = MidiPlayer() # Assuming default SF is fine
            if player.fs:
                player.play_midi_file("non_existent_midi.mid")
        except MidiPlayerError as e:
            print(f"Caught expected MidiPlayerError (Test 4 - non-existent MIDI): {e}")
        finally:
            if player: del player; player = None

        print("\nTest 5: Playback with corrupted MIDI file...")
        corrupted_midi_path = "corrupted_midi.mid"
        with open(corrupted_midi_path, 'w') as f: f.write("MThd_corrupted_data_not_really_midi")
        try:
            player = MidiPlayer() # Assuming default SF is fine
            if player.fs:
                player.play_midi_file(corrupted_midi_path)
        except MidiPlayerError as e:
            print(f"Caught expected MidiPlayerError (Test 5 - corrupted MIDI): {e}")
        finally:
            if os.path.exists(corrupted_midi_path): os.remove(corrupted_midi_path)
            if player: del player; player = None

    finally:
        if os.path.exists(dummy_midi_path):
            os.remove(dummy_midi_path)
            print(f"Removed dummy MIDI file: {dummy_midi_path}")

    print("\n--- End of MidiPlayer Test ---")
