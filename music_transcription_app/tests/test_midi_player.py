import unittest
from unittest import mock
import os
import sys

# Add src directory to sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../src')))

from midi_player import MidiPlayer, MidiPlayerError, GENERAL_MIDI_INSTRUMENTS
import mido

# This will be the object we assert calls on, returned by the mocked Synth class
mock_synth_instance_for_tests = mock.MagicMock(name="shared_mock_synth_instance")

class TestMidiPlayerInitialization(unittest.TestCase):

    def setUp(self):
        mock_synth_instance_for_tests.reset_mock()
        # Default behavior for sfload on the shared instance
        mock_synth_instance_for_tests.sfload.return_value = 1
        mock_synth_instance_for_tests.start.return_value = None
        # The mock_synth_class is passed to each test method by its decorators.
        # No need to configure a class-level mock here in setUp.

    @mock.patch('os.path.exists')
    @mock.patch('midi_player.fluidsynth.Synth') # Patches 'midi_player.fluidsynth.Synth'
    def test_init_with_specified_real_soundfont_success(self, mock_synth_class, mock_os_exists):
        print("\nRunning test_init_with_specified_real_soundfont_success")
        mock_synth_class.return_value = mock_synth_instance_for_tests # Synth() will return our shared instance

        real_sf_path = "/usr/share/sounds/sf2/FluidR3_GM.sf2"
        mock_os_exists.side_effect = lambda p: p == real_sf_path
        mock_synth_instance_for_tests.sfload.return_value = 1

        player = MidiPlayer(sound_font_path=real_sf_path)

        mock_synth_class.assert_called_once()
        mock_synth_instance_for_tests.sfload.assert_called_once_with(real_sf_path)
        mock_synth_instance_for_tests.start.assert_called_once()
        self.assertEqual(player.sfid, 1)

    @mock.patch('os.path.exists')
    @mock.patch('midi_player.fluidsynth.Synth')
    def test_init_with_specified_soundfont_not_found(self, mock_synth_class, mock_os_exists):
        print("\nRunning test_init_with_specified_soundfont_not_found")
        mock_synth_class.return_value = mock_synth_instance_for_tests
        mock_os_exists.return_value = False

        with self.assertRaisesRegex(MidiPlayerError, "Specified SoundFont file not found: bad.sf2"):
            MidiPlayer(sound_font_path="bad.sf2")
        mock_synth_class.assert_called_once()
        mock_synth_instance_for_tests.sfload.assert_not_called()

    @mock.patch('os.path.exists')
    @mock.patch('midi_player.fluidsynth.Synth')
    @mock.patch('midi_player.fluidsynth.FLUID_FAILED', new_callable=lambda: -1) # Patch the constant directly
    def test_init_with_specified_soundfont_load_fail(self, mock_fluid_failed, mock_synth_class, mock_os_exists):
        print("\nRunning test_init_with_specified_soundfont_load_fail")
        mock_synth_class.return_value = mock_synth_instance_for_tests
        mock_os_exists.return_value = True
        mock_synth_instance_for_tests.sfload.return_value = -1 # FLUID_FAILED

        with self.assertRaisesRegex(MidiPlayerError, "Failed to load SoundFont: 'test.sf2'"):
            MidiPlayer(sound_font_path="test.sf2")
        mock_synth_class.assert_called_once()
        mock_synth_instance_for_tests.sfload.assert_called_once_with("test.sf2")

    @mock.patch('os.path.exists')
    @mock.patch('midi_player.fluidsynth.Synth')
    def test_init_with_default_soundfont_found_and_loaded(self, mock_synth_class, mock_os_exists):
        print("\nRunning test_init_with_default_soundfont_found_and_loaded")
        mock_synth_class.return_value = mock_synth_instance_for_tests

        default_sf_path = MidiPlayer._DEFAULT_SF_PATHS[0]
        mock_os_exists.side_effect = lambda p: p == default_sf_path
        mock_synth_instance_for_tests.sfload.return_value = 1

        player = MidiPlayer()

        mock_synth_class.assert_called_once()
        mock_synth_instance_for_tests.sfload.assert_called_once_with(default_sf_path)
        self.assertEqual(player.sfid, 1)
        mock_synth_instance_for_tests.start.assert_called_once()

    @mock.patch('os.path.exists')
    @mock.patch('midi_player.fluidsynth.Synth')
    @mock.patch('midi_player.fluidsynth.FLUID_FAILED', new_callable=lambda: -1)
    def test_init_no_soundfont_found_or_loaded(self, mock_fluid_failed, mock_synth_class, mock_os_exists):
        print("\nRunning test_init_no_soundfont_found_or_loaded")
        mock_synth_class.return_value = mock_synth_instance_for_tests
        mock_os_exists.return_value = False
        mock_synth_instance_for_tests.sfload.return_value = -1

        with self.assertRaisesRegex(MidiPlayerError, "No SoundFont loaded. A SoundFont"):
            MidiPlayer()
        mock_synth_class.assert_called_once()

    @mock.patch('midi_player.fluidsynth.Synth') # Patch where Synth is looked up
    def test_init_fluidsynth_synth_creation_fails(self, mock_synth_class): # Mock is passed as argument
        print("\nRunning test_init_fluidsynth_synth_creation_fails")
        # Make Synth() constructor raise a generic Exception, as if C lib failed critically
        mock_synth_class.side_effect = RuntimeError("Synth C-level init failed")

        with self.assertRaisesRegex(MidiPlayerError, "Failed to initialize FluidSynth synthesizer: Synth C-level init failed"):
            MidiPlayer()
        mock_synth_class.assert_called_once()


class TestMidiPlayerPlayback(unittest.TestCase):
    MockSynthClassGlobalPlayback = mock.MagicMock(name="PlaybackMockSynthClass")

    def setUp(self):
        mock_synth_instance_for_tests.reset_mock()
        self.MockSynthClassGlobalPlayback.reset_mock()
        self.MockSynthClassGlobalPlayback.return_value = mock_synth_instance_for_tests

        mock_synth_instance_for_tests.sfload.return_value = 1
        mock_synth_instance_for_tests.start.return_value = None

        # Patch os.path.exists to allow SF loading for player instantiation
        # This patch is active for the duration of setUp and each test method if not overridden
        self.os_path_exists_patcher = mock.patch('os.path.exists', return_value=True)
        self.mock_os_exists = self.os_path_exists_patcher.start()

        # Patch Synth for playback tests
        self.synth_patcher = mock.patch('midi_player.fluidsynth.Synth', new=self.MockSynthClassGlobalPlayback)
        self.mock_synth_class = self.synth_patcher.start()

        try:
            self.player = MidiPlayer(sound_font_path="dummy_playback.sf2")
            self.player.fs = mock_synth_instance_for_tests # Ensure it uses the shared mock
            self.player.sfid = 1 # Ensure sfid is set
        except MidiPlayerError as e:
            self.fail(f"TestMidiPlayerPlayback setUp failed: {e}")

        mock_synth_instance_for_tests.noteon.reset_mock()
        mock_synth_instance_for_tests.noteoff.reset_mock()
        mock_synth_instance_for_tests.program_select.reset_mock()


    def tearDown(self):
        self.os_path_exists_patcher.stop()
        self.synth_patcher.stop()

    @mock.patch('mido.MidiFile')
    def test_play_midi_file_simple_notes(self, mock_mido_midi_file):
        print("\nRunning test_play_midi_file_simple_notes")
        mock_mid = mock.MagicMock()
        mock_mid.length = 1.0
        msg_note_on = mido.Message('note_on', channel=0, note=60, velocity=64) # time is handled by mid.play()
        msg_note_off = mido.Message('note_off', channel=0, note=60, velocity=64)
        mock_mid.play.return_value = [msg_note_on, msg_note_off] # Simulate timed messages
        mock_mido_midi_file.return_value = mock_mid

        self.player.play_midi_file("dummy.mid", instrument_id=0)

        mock_synth_instance_for_tests.program_select.assert_called_with(0, self.player.sfid, 0, 0)
        mock_synth_instance_for_tests.noteon.assert_called_once_with(0, 60, 64)
        mock_synth_instance_for_tests.noteoff.assert_called_once_with(0, 60)
        mock_mido_midi_file.assert_called_once_with("dummy.mid")

    @mock.patch('mido.MidiFile')
    def test_instrument_selection(self, mock_mido_midi_file):
        print("\nRunning test_instrument_selection")
        mock_mid = mock.MagicMock()
        mock_mid.length = 0.1
        msg_prog_change_in_file = mido.Message('program_change', channel=1, program=10)
        msg_note_on = mido.Message('note_on', channel=0, note=72, velocity=80)
        mock_mid.play.return_value = [msg_prog_change_in_file, msg_note_on]
        mock_mido_midi_file.return_value = mock_mid

        self.player.play_midi_file("dummy.mid", instrument_id=5)

        mock_synth_instance_for_tests.program_select.assert_any_call(0, self.player.sfid, 0, 5)
        mock_synth_instance_for_tests.program_select.assert_any_call(1, self.player.sfid, 0, 10)
        mock_synth_instance_for_tests.noteon.assert_called_once_with(0, 72, 80)

    def test_play_midi_file_not_found(self):
        print("\nRunning test_play_midi_file_not_found")
        # Override os.path.exists specifically for this test's check within play_midi_file
        with mock.patch('os.path.exists', return_value=False):
            with self.assertRaisesRegex(MidiPlayerError, "MIDI file not found: dummy_missing.mid"):
                self.player.play_midi_file("dummy_missing.mid")

    @mock.patch('mido.MidiFile')
    def test_play_midi_corrupted_file(self, mock_mido_midi_file):
        print("\nRunning test_play_midi_corrupted_file")
        # os.path.exists for SF loading in setUp is True.
        # os.path.exists for MIDI file in play_midi_file will be True by default from setUp patch.
        # We need mido.MidiFile() to raise the error.
        mock_mido_midi_file.side_effect = ValueError("Mocked Mido: Corrupted MIDI")

        with self.assertRaisesRegex(MidiPlayerError, "Error parsing MIDI file 'corrupt.mid': Mocked Mido: Corrupted MIDI"):
            self.player.play_midi_file("corrupt.mid")

if __name__ == '__main__':
    unittest.main(verbosity=2)
