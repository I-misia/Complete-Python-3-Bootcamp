from PIL import Image, ImageDraw, ImageFont
import os
import mido # Moved mido here as it's used by generate_charts_from_midi
from music21 import pitch as m21pitch # Moved music21 here for the same reason

# Attempt to import Tkinter components for the GUI class, but allow script to run without them
try:
    import tkinter as tk
    from tkinter import filedialog, messagebox
    from PIL import ImageTk
    import tempfile
    TKINTER_AVAILABLE = True
except ImportError:
    TKINTER_AVAILABLE = False
    print("Warning: Tkinter or Pillow's ImageTk not found. GUI functionality will be disabled.")

# --- Configuration ---
CANVAS_WIDTH = 350
CANVAS_HEIGHT = 650
BACKGROUND_COLOR = "#f0f0f0"
KEY_OUTLINE_COLOR = "#333333"
KEY_OPEN_COLOR = "#cccccc"
KEY_PRESSED_COLOR = "#4a90e2"
try:
    FONT = ImageFont.truetype("arial.ttf", 10)
except IOError:
    FONT = ImageFont.load_default()

KEY_SPECS = {
    "K_OCTAVE":          {"pos": (60, 60), "shape": "oval", "size": (20, 25), "label": "Oct"},
    "K_LH_PALM_D":       {"pos": (60, 115), "shape": "oval", "size": (22, 32), "label": "PD"},
    "K_LH_PALM_Eb":      {"pos": (35, 135), "shape": "oval", "size": (22, 32), "label": "PEb"},
    "K_LH_PALM_F":       {"pos": (60, 155), "shape": "oval", "size": (22, 32), "label": "PF"},
    "K_LHF":             {"pos": (100, 170), "shape": "circle", "size": (18, 18), "label": "Ff"},
    "K_LH1":             {"pos": (100, 205), "shape": "circle", "size": (32, 32), "label": "LH1"},
    "K_LH_BIS":          {"pos": (130, 220), "shape": "circle", "size": (12, 12), "label": "Bis"},
    "K_LH2":             {"pos": (100, 245), "shape": "circle", "size": (32, 32), "label": "LH2"},
    "K_LH3":             {"pos": (100, 285), "shape": "circle", "size": (32, 32), "label": "LH3"},
    "K_LH_PINKY_GS":     {"pos": (70, 345), "shape": "rect", "size": (30, 22), "label": "G#"},
    "K_LH_PINKY_CS":     {"pos": (40, 380), "shape": "rect", "size": (22, 30), "label": "C#"},
    "K_LH_PINKY_B":      {"pos": (70, 380), "shape": "rect", "size": (22, 30), "label": "B"},
    "K_LH_PINKY_BB":     {"pos": (100, 380), "shape": "rect", "size": (22, 30), "label": "Bb"},
    "K_RH1":             {"pos": (200, 205), "shape": "circle", "size": (32, 32), "label": "RH1"},
    "K_RH_ALT_FS":       {"pos": (235, 220), "shape": "circle", "size": (12, 12), "label": "A F#"},
    "K_RH2":             {"pos": (200, 245), "shape": "circle", "size": (32, 32), "label": "RH2"},
    "K_RH3":             {"pos": (200, 285), "shape": "circle", "size": (32, 32), "label": "RH3"},
    "K_RH_SIDE_E":       {"pos": (255, 195), "shape": "oval", "size": (20, 35), "label": "SE"},
    "K_RH_SIDE_C":       {"pos": (255, 235), "shape": "oval", "size": (20, 35), "label": "SC"},
    "K_RH_SIDE_BB":      {"pos": (255, 275), "shape": "oval", "size": (20, 35), "label": "SBb"},
    "K_RH_HIGH_FS":      {"pos": (250, 150), "shape": "oval", "size": (18, 28), "label": "HF#"},
    "K_RH_PINKY_Eb":     {"pos": (230, 340), "shape": "rect", "size": (30, 22), "label": "Eb"},
    "K_RH_PINKY_C":      {"pos": (230, 370), "shape": "rect", "size": (30, 22), "label": "C"},
}
FINGERING_MAP_POC = {
    "Bb3": {"K_LH1", "K_LH2", "K_LH3", "K_LH_PINKY_BB", "K_RH1", "K_RH2", "K_RH3", "K_RH_PINKY_C"},
    "B3":  {"K_LH1", "K_LH2", "K_LH3", "K_LH_PINKY_B",  "K_RH1", "K_RH2", "K_RH3", "K_RH_PINKY_C"},
    "C4":  {"K_LH1", "K_LH2", "K_LH3", "K_RH1", "K_RH2", "K_RH3", "K_RH_PINKY_C"},
    "C#4": {"K_LH1", "K_LH2", "K_LH3", "K_RH1", "K_RH2", "K_RH3", "K_LH_PINKY_CS"},
    "D4":  {"K_LH1", "K_LH2", "K_LH3", "K_RH1", "K_RH2", "K_RH3"},
    "Eb4": {"K_LH1", "K_LH2", "K_LH3", "K_RH1", "K_RH2", "K_RH3", "K_RH_PINKY_Eb"},
    "E4":  {"K_LH1", "K_LH2", "K_LH3", "K_RH1", "K_RH2"},
    "F4":  {"K_LH1", "K_LH2", "K_LH3", "K_RH1"},
    "F#4": {"K_LH1", "K_LH2", "K_LH3", "K_RH2"},
    "G4":  {"K_LH1", "K_LH2", "K_LH3"},
    "G#4": {"K_LH1", "K_LH2", "K_LH3", "K_LH_PINKY_GS"},
    "A4":  {"K_LH1", "K_LH2"},
    "Bb4": {"K_LH1", "K_LH_BIS"},
    "B4":  {"K_LH1"},
    "C5":  {"K_LH2"},
    "C#5": set(),
    "D5":  {"K_OCTAVE", "K_LH1", "K_LH2", "K_LH3", "K_RH1", "K_RH2", "K_RH3"},
    "Eb5": {"K_OCTAVE", "K_LH1", "K_LH2", "K_LH3", "K_RH1", "K_RH2", "K_RH3", "K_RH_PINKY_Eb"},
    "E5":  {"K_OCTAVE", "K_LH1", "K_LH2", "K_LH3", "K_RH1", "K_RH2"},
    "F5":  {"K_OCTAVE", "K_LH1", "K_LH2", "K_LH3", "K_RH1"},
    "F#5": {"K_OCTAVE", "K_LH1", "K_LH2", "K_LH3", "K_RH2"},
    "G5":  {"K_OCTAVE", "K_LH1", "K_LH2", "K_LH3"},
    "G#5": {"K_OCTAVE", "K_LH1", "K_LH2", "K_LH3", "K_LH_PINKY_GS"},
    "A5":  {"K_OCTAVE", "K_LH1", "K_LH2"},
    "Bb5": {"K_OCTAVE", "K_LH1", "K_LH_BIS"},
    "B5":  {"K_OCTAVE", "K_LH1"},
    "C6":  {"K_OCTAVE", "K_LH2"},
    "C#6": {"K_OCTAVE"},
    "D6":  {"K_OCTAVE", "K_LH_PALM_D"},
    "Eb6": {"K_OCTAVE", "K_LH_PALM_D", "K_LH_PALM_Eb"},
    "E6":  {"K_OCTAVE", "K_LH_PALM_D", "K_LH_PALM_Eb", "K_LH_PALM_F"},
    "F6":  {"K_OCTAVE", "K_LH_PALM_F", "K_RH_SIDE_C"},
    "F#6": {"K_OCTAVE", "K_LH_PALM_F", "K_RH_HIGH_FS"},
}
# --- End Configuration ---

def draw_fingering_chart(note_id, output_filename=None, show_labels=False):
    img = Image.new("RGB", (CANVAS_WIDTH, CANVAS_HEIGHT), BACKGROUND_COLOR)
    draw = ImageDraw.Draw(img)
    pressed_keys = FINGERING_MAP_POC.get(note_id, set())
    if not pressed_keys and note_id not in FINGERING_MAP_POC and note_id != "C#5":
        print(f"Warning: Fingering for note '{note_id}' not found. Drawing all keys open.")

    for key_code, spec in KEY_SPECS.items():
        pos = spec["pos"]
        shape = spec["shape"]
        size = spec["size"]
        color = KEY_PRESSED_COLOR if key_code in pressed_keys else KEY_OPEN_COLOR
        x0 = pos[0] - size[0] // 2
        y0 = pos[1] - size[1] // 2
        x1 = pos[0] + size[0] // 2
        y1 = pos[1] + size[1] // 2
        if shape == "circle" or shape == "oval":
            draw.ellipse([(x0, y0), (x1, y1)], fill=color, outline=KEY_OUTLINE_COLOR, width=1)
        elif shape == "rect":
            draw.rectangle([(x0, y0), (x1, y1)], fill=color, outline=KEY_OUTLINE_COLOR, width=1)
        if show_labels and "label" in spec:
            label_x = pos[0] - draw.textlength(spec["label"], font=FONT) // 2
            label_y = pos[1] - FONT.getbbox("A")[3] // 2
            draw.text((label_x, label_y), spec["label"], fill="#000000", font=FONT)

    if output_filename:
        img.save(output_filename)
        # Removed print from here, will be handled by caller
    return img

def generate_charts_from_midi(midi_file_path, output_dir_base="output_sax_charts_sequences"):
    """
    Parses a MIDI file and generates a sequence of fingering chart images
    for recognized notes in a dedicated subdirectory.
    """
    if not os.path.exists(midi_file_path):
        print(f"Error: MIDI file not found at '{midi_file_path}'.")
        return None

    midi_filename_stem = os.path.splitext(os.path.basename(midi_file_path))[0]

    # Use script's parent directory as the root for output_dir_base
    script_parent_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    specific_output_dir = os.path.join(script_parent_dir, output_dir_base, midi_filename_stem + "_charts")

    try:
        os.makedirs(specific_output_dir, exist_ok=True)
        print(f"Output directory for charts: {specific_output_dir}")
    except OSError as e:
        print(f"Error creating output directory '{specific_output_dir}': {e}")
        return None

    try:
        mid = mido.MidiFile(midi_file_path)
        print(f"\nProcessing MIDI file: {midi_file_path} (Duration: {mid.length:.2f}s)")
        chart_count = 0
        note_sequence_index = 0 # For sequential naming

        if not mid.tracks:
            print("MIDI file contains no tracks.")
            return specific_output_dir

        # For PoC, process first track. Consider merging tracks for more robust note ordering.
        # merged_track = mido.merge_tracks(mid.tracks) # Alternative for processing all notes in order

        for track_idx, track in enumerate(mid.tracks): # Iterate all tracks
            print(f"Processing Track {track_idx}...")
            current_time = 0
            for msg_idx, msg in enumerate(track):
                current_time += msg.time # Mido messages have delta time
                if msg.type == 'note_on' and msg.velocity > 0:
                    midi_pitch = msg.note
                    try:
                        p = m21pitch.Pitch()
                        p.midi = midi_pitch
                        note_name_m21 = p.nameWithOctave # e.g., "B-3", "C#4"

                        # Normalize for FINGERING_MAP_POC keys (e.g., "Bb3", "C#4")
                        lookup_note_name = note_name_m21.replace('-', 'b')

                        print(f"  Track {track_idx} Time {current_time:.2f}s: MIDI pitch {midi_pitch} -> {note_name_m21} (lookup: {lookup_note_name})")

                        if lookup_note_name in FINGERING_MAP_POC:
                            note_sequence_index += 1
                            # Sanitize filename (replace '#' with 's', 'b' with 'bf' for flat)
                            safe_filename_note = lookup_note_name.replace('#', 's').replace('b', 'bf')
                            filename = f"{note_sequence_index:03d}_{safe_filename_note}.png"
                            full_output_path = os.path.join(specific_output_dir, filename)

                            draw_fingering_chart(lookup_note_name, output_filename=full_output_path, show_labels=True)
                            print(f"    Generated: {full_output_path}")
                            chart_count += 1
                        else:
                            print(f"    -> Note '{lookup_note_name}' not in PoC fingering map, skipping.")
                    except Exception as e_pitch:
                        print(f"    Error processing MIDI pitch {midi_pitch}: {e_pitch}")

        if chart_count > 0:
            print(f"\nSuccessfully generated {chart_count} fingering chart(s) in '{specific_output_dir}'.")
        else:
            print("\nNo fingering charts generated (no matching notes found or MIDI track empty).")
        return specific_output_dir

    except mido.ParserError:
        print(f"Error: Could not parse MIDI file '{midi_file_path}'. It may be corrupted.")
    except FileNotFoundError: # Should be caught by initial check, but as safeguard
         print(f"Error: MIDI file disappeared: '{midi_file_path}'.")
    except Exception as e:
        print(f"An unexpected error occurred while processing MIDI file '{midi_file_path}': {e}")
    return None


if TKINTER_AVAILABLE:
    class FingeringChartViewer:
        def __init__(self, master):
            self.master = master
            master.title("Saxophone Fingering Chart Viewer")
            self.current_midi_notes = []
            self.current_note_index = -1
            self.temp_image_path = None

            control_frame = tk.Frame(master)
            control_frame.pack(pady=10)
            self.btn_load_midi = tk.Button(control_frame, text="Load MIDI File", command=self.load_midi_file)
            self.btn_load_midi.pack(side=tk.LEFT, padx=5)
            self.btn_prev_note = tk.Button(control_frame, text="Previous Note", command=self.prev_note, state=tk.DISABLED)
            self.btn_prev_note.pack(side=tk.LEFT, padx=5)
            self.btn_next_note = tk.Button(control_frame, text="Next Note", command=self.next_note, state=tk.DISABLED)
            self.btn_next_note.pack(side=tk.LEFT, padx=5)
            self.lbl_note_name_var = tk.StringVar()
            self.lbl_note_name_var.set("Current Note: N/A")
            self.lbl_note_name = tk.Label(master, textvariable=self.lbl_note_name_var, font=("Arial", 14))
            self.lbl_note_name.pack(pady=5)
            self.lbl_image = tk.Label(master)
            self.lbl_image.pack(pady=10, padx=10)
            self.display_chart_for_note(None)

        def load_midi_file(self):
            filepath = filedialog.askopenfilename(
                title="Select MIDI File",
                filetypes=(("MIDI files", "*.mid *.midi"), ("All files", "*.*"))
            )
            if not filepath: return
            self.current_midi_notes = []
            self.current_note_index = -1
            self.lbl_note_name_var.set("Current Note: N/A")
            self.display_chart_for_note(None)
            try:
                mid = mido.MidiFile(filepath)
                print(f"Processing MIDI: {filepath}")
                time_counter = 0
                # For UI, better to merge tracks to get a single chronological sequence of notes
                merged_track = mido.merge_tracks(mid.tracks) if mid.tracks else []

                processed_notes_in_sequence = [] # To store (note_name_for_map, original_m21_name, unique_id)
                msg_seq_idx = 0

                for msg in merged_track:
                    if msg.type == 'note_on' and msg.velocity > 0:
                        p = m21pitch.Pitch()
                        p.midi = msg.note
                        note_name_m21 = p.nameWithOctave
                        lookup_note_name = note_name_m21.replace('-', 'b')
                        if lookup_note_name in FINGERING_MAP_POC:
                            processed_notes_in_sequence.append( (lookup_note_name, note_name_m21, msg_seq_idx) )
                        msg_seq_idx +=1

                self.current_midi_notes = processed_notes_in_sequence
                if self.current_midi_notes:
                    self.current_note_index = 0
                    self.display_chart_for_note(self.current_midi_notes[0][0]) # Display name is map key
                else:
                    messagebox.showinfo("MIDI Info", "No notes found with known fingerings.")
            except Exception as e:
                messagebox.showerror("MIDI Error", f"Could not parse MIDI file: {e}")
            self.update_button_states()

        def display_chart_for_note(self, note_name_for_map):
            # ... (rest of this method remains largely the same, using tempfile) ...
            if self.temp_image_path and os.path.exists(self.temp_image_path):
                try: os.remove(self.temp_image_path)
                except OSError as e: print(f"Warning: Could not remove temp image {self.temp_image_path}: {e}")

            pil_img = None
            display_text_for_label = "Load MIDI to View Charts"

            if note_name_for_map and note_name_for_map in FINGERING_MAP_POC:
                pil_img = draw_fingering_chart(note_name_for_map, output_filename=None, show_labels=True)
                # Find original m21 name for display if possible, otherwise use map key
                current_m21_name = note_name_for_map
                if self.current_midi_notes and self.current_note_index != -1:
                     # current_midi_notes stores (map_key, original_m21_name, unique_id)
                     if self.current_midi_notes[self.current_note_index][0] == note_name_for_map:
                         current_m21_name = self.current_midi_notes[self.current_note_index][1]
                display_text_for_label = f"Note: {current_m21_name} (Map Key: {note_name_for_map})"

            elif note_name_for_map: # Note requested but not in map
                pil_img = Image.new("RGB", (CANVAS_WIDTH, CANVAS_HEIGHT), BACKGROUND_COLOR)
                draw = ImageDraw.Draw(pil_img)
                text = f"No chart for: {note_name_for_map}"
                ts_x, ts_y, ts_w, ts_h = draw.textbbox((0,0), text, font=FONT)
                draw.text(((CANVAS_WIDTH - ts_w) / 2, (CANVAS_HEIGHT - ts_h) / 2), text, fill="#aa3333", font=FONT)
                display_text_for_label = f"Note: {note_name_for_map} (Not in map)"
            else: # No note selected (initial state or cleared)
                pil_img = Image.new("RGB", (CANVAS_WIDTH, CANVAS_HEIGHT), BACKGROUND_COLOR)
                draw = ImageDraw.Draw(pil_img)
                ts_x, ts_y, ts_w, ts_h = draw.textbbox((0,0), "Load MIDI File", font=FONT)
                draw.text(((CANVAS_WIDTH - ts_w) / 2, (CANVAS_HEIGHT - ts_h) / 2), "Load MIDI File", fill="#666666", font=FONT)

            self.lbl_note_name_var.set(display_text_for_label)

            with tempfile.NamedTemporaryFile(delete=False, suffix=".png") as tmpfile:
                pil_img.save(tmpfile, "PNG")
                self.temp_image_path = tmpfile.name

            photo_img = ImageTk.PhotoImage(Image.open(self.temp_image_path))
            self.lbl_image.config(image=photo_img)
            self.lbl_image.image = photo_img

        def next_note(self):
            if not self.current_midi_notes or self.current_note_index >= len(self.current_midi_notes) - 1: return
            self.current_note_index += 1
            self.display_chart_for_note(self.current_midi_notes[self.current_note_index][0])
            self.update_button_states()

        def prev_note(self):
            if not self.current_midi_notes or self.current_note_index <= 0: return
            self.current_note_index -= 1
            self.display_chart_for_note(self.current_midi_notes[self.current_note_index][0])
            self.update_button_states()

        def update_button_states(self):
            if not self.current_midi_notes or self.current_note_index == -1 :
                self.btn_prev_note.config(state=tk.DISABLED); self.btn_next_note.config(state=tk.DISABLED)
            else:
                self.btn_prev_note.config(state=tk.NORMAL if self.current_note_index > 0 else tk.DISABLED)
                self.btn_next_note.config(state=tk.NORMAL if self.current_note_index < len(self.current_midi_notes) - 1 else tk.DISABLED)

        def on_close(self):
            if self.temp_image_path and os.path.exists(self.temp_image_path):
                try: os.remove(self.temp_image_path)
                except OSError as e: print(f"Warning: Could not remove temp image on close: {e}")
            self.master.destroy()

if __name__ == "__main__":
    # Check if Tkinter is available before trying to launch the GUI
    if TKINTER_AVAILABLE:
        print("--- Launching Saxophone Fingering Chart Viewer GUI ---")
        root = tk.Tk()
        app = FingeringChartViewer(root)
        root.protocol("WM_DELETE_WINDOW", app.on_close)
        root.mainloop()
    else:
        print("--- Tkinter GUI is not available. Running command-line test for generate_charts_from_midi ---")
        # Fallback to CLI test if no Tkinter
        current_script_dir = os.path.dirname(os.path.abspath(__file__))
        poc_output_dir = os.path.join(current_script_dir, '..', 'output_fingering_charts_cli_poc')
        if not os.path.exists(poc_output_dir):
            os.makedirs(poc_output_dir)
            print(f"Created CLI PoC output directory: {poc_output_dir}")

        test_midi_filename = "poc_cli_test_notes.mid"
        try:
            mid = mido.MidiFile()
            track = mido.MidiTrack()
            mid.tracks.append(track)
            notes_for_midi = {"G4": 67, "A4": 69, "C5": 72, "C#5": 73, "Bb3": 58}
            time_delta = 0
            for name, midi_val in notes_for_midi.items():
                track.append(mido.Message('note_on', note=midi_val, velocity=64, time=time_delta))
                track.append(mido.Message('note_off', note=midi_val, velocity=64, time=mid.ticks_per_beat // 2))
                time_delta = 0
            mid.save(test_midi_filename)
            print(f"\nCreated test MIDI file for CLI: {test_midi_filename}")
            generate_charts_from_midi(test_midi_filename, output_dir_base=os.path.basename(poc_output_dir))
        except Exception as e:
            print(f"Error in CLI main block: {e}")
        finally:
            if os.path.exists(test_midi_filename):
                os.remove(test_midi_filename)
                print(f"Removed CLI test MIDI file: {test_midi_filename}")
        print("\nCLI PoC chart generation process complete.")
