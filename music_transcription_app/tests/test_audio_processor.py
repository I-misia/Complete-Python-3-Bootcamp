import unittest
import os
import sys

# Add src directory to sys.path to allow importing audio_processor
# This assumes the tests are run from the project root or the 'tests' directory.
# For robust execution, it's better if the package structure allows direct imports,
# or if a test runner handles PYTHONPATH. For now, this makes it runnable directly.
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../src')))

from audio_processor import load_and_analyze_audio

class TestAudioProcessor(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        """Set up for all tests in this class."""
        cls.base_dir = os.path.dirname(os.path.abspath(__file__))
        cls.sample_audio_dir = os.path.join(cls.base_dir, "sample_audio")
        cls.valid_wav_path = os.path.join(cls.sample_audio_dir, "simple_tone.wav")

        # Create a dummy empty file for testing invalid audio format
        cls.invalid_audio_path = os.path.join(cls.sample_audio_dir, "empty_file.wav")
        with open(cls.invalid_audio_path, 'w') as f:
            pass # Create an empty file

        cls.non_existent_file_path = os.path.join(cls.sample_audio_dir, "non_existent.wav")

    @classmethod
    def tearDownClass(cls):
        """Clean up after all tests in this class."""
        if os.path.exists(cls.invalid_audio_path):
            os.remove(cls.invalid_audio_path)

    def test_load_valid_audio(self):
        """Test loading and analyzing a valid WAV file."""
        print(f"\n[TestAudioProcessor] Running test_load_valid_audio with: {self.valid_wav_path}")
        self.assertTrue(os.path.exists(self.valid_wav_path), "Valid WAV file does not exist for test.")

        pitches, beats = load_and_analyze_audio(self.valid_wav_path)

        self.assertIsNotNone(pitches, "Pitches should not be None for valid audio.")
        self.assertIsNotNone(beats, "Beats should not be None for valid audio.")
        self.assertTrue(len(pitches) > 0, "Pitches array should not be empty for a tone.")
        # For a pure sine wave, beat detection might not find any beats.
        # So, we check that the beats array is not None and has a length >= 0.
        self.assertTrue(len(beats) >= 0, "Beats array should have length >= 0.")
        print("[TestAudioProcessor] test_load_valid_audio PASSED")

    def test_load_non_existent_file(self):
        """Test loading a non-existent audio file."""
        print(f"\n[TestAudioProcessor] Running test_load_non_existent_file with: {self.non_existent_file_path}")
        # Expecting (None, None) and an error message to be printed by the function
        pitches, beats = load_and_analyze_audio(self.non_existent_file_path)
        self.assertIsNone(pitches, "Pitches should be None for non-existent file.")
        self.assertIsNone(beats, "Beats should be None for non-existent file.")
        # We could also capture stdout to check for the specific error message.
        print("[TestAudioProcessor] test_load_non_existent_file PASSED (handled as expected)")

    def test_load_invalid_audio_format(self):
        """Test loading an invalid audio file (e.g., an empty file)."""
        print(f"\n[TestAudioProcessor] Running test_load_invalid_audio_format with: {self.invalid_audio_path}")
        self.assertTrue(os.path.exists(self.invalid_audio_path), "Invalid (empty) WAV file does not exist for test.")

        # Expecting (None, None) and an error message from librosa/audioread
        pitches, beats = load_and_analyze_audio(self.invalid_audio_path)
        self.assertIsNone(pitches, "Pitches should be None for invalid audio format.")
        self.assertIsNone(beats, "Beats should be None for invalid audio format.")
        print("[TestAudioProcessor] test_load_invalid_audio_format PASSED (handled as expected)")

if __name__ == '__main__':
    # This allows running the tests directly from the command line
    # e.g., python test_audio_processor.py
    # It's better to use `python -m unittest discover` from the project root.
    unittest.main(verbosity=2)
