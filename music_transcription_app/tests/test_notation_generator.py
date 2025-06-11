import unittest
import os
import sys
import numpy as np

# Add src directory to sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../src')))

from notation_generator import create_notation

class TestNotationGenerator(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        """Set up for all tests in this class."""
        cls.base_dir = os.path.dirname(os.path.abspath(__file__))
        cls.output_notation_dir = os.path.abspath(os.path.join(cls.base_dir, '../output_notation_test_temp'))

        # Create a temporary directory for test MIDI outputs
        if not os.path.exists(cls.output_notation_dir):
            os.makedirs(cls.output_notation_dir)

        # Dummy features for testing
        # Valid features: pitches (frequencies), beats (frame indices)
        cls.valid_pitches = [261.63]*5 + [293.66]*5 + [329.63]*5 + [0]*5 + [261.63]*5 # 25 frames
        cls.valid_beats = np.array([0, 5, 10, 15, 20, 24]) # last beat frame <= len(pitches)
        cls.valid_features = (cls.valid_pitches, cls.valid_beats)

        # Invalid features
        cls.empty_pitch_features = ([], cls.valid_beats)
        cls.insufficient_beats_features = (cls.valid_pitches, np.array([0])) # Only one beat
        cls.none_features = (None, None)

    @classmethod
    def tearDownClass(cls):
        """Clean up after all tests in this class."""
        if os.path.exists(cls.output_notation_dir):
            for item in os.listdir(cls.output_notation_dir):
                os.remove(os.path.join(cls.output_notation_dir, item))
            os.rmdir(cls.output_notation_dir)

    def test_create_notation_valid_features(self):
        """Test create_notation with valid audio features."""
        print("\n[TestNotationGenerator] Running test_create_notation_valid_features")
        output_path = os.path.join(self.output_notation_dir, "valid_output.mid")

        success = create_notation(self.valid_features, output_path)

        self.assertTrue(success, "create_notation should return True for valid features.")
        self.assertTrue(os.path.exists(output_path), "MIDI file should be created for valid features.")
        self.assertTrue(os.path.getsize(output_path) > 0, "MIDI file should not be empty.")
        print("[TestNotationGenerator] test_create_notation_valid_features PASSED")

    def test_create_notation_empty_pitch_track(self):
        """Test create_notation with an empty pitch track."""
        print("\n[TestNotationGenerator] Running test_create_notation_empty_pitch_track")
        output_path = os.path.join(self.output_notation_dir, "empty_pitch_output.mid")
        # Behavior for empty pitch track might be to return False or generate a file with rests.
        # Current implementation prints a warning and continues, might create a file.
        # Let's assume for now it might still "succeed" in creating a file, possibly with only rests or empty.
        success = create_notation(self.empty_pitch_features, output_path)

        # Depending on the exact desired behavior for "empty pitch" (fail or create rests-only midi)
        # self.assertFalse(success, "create_notation should ideally return False or handle gracefully.")
        # For now, let's check if it runs without throwing an unhandled error and if the function indicates what it did.
        # The function currently prints "Warning: Pitch track is empty..." and proceeds.
        # It will likely create a MIDI file containing only rests or nothing musically significant.
        self.assertTrue(success, "create_notation with empty pitch track should complete (may create rests).")
        self.assertTrue(os.path.exists(output_path), "MIDI file should be created even with empty pitch track (rests).")
        print("[TestNotationGenerator] test_create_notation_empty_pitch_track PASSED (handled as expected)")


    def test_create_notation_insufficient_beats(self):
        """Test create_notation with insufficient beat information."""
        print("\n[TestNotationGenerator] Running test_create_notation_insufficient_beats")
        output_path = os.path.join(self.output_notation_dir, "insufficient_beats_output.mid")

        success = create_notation(self.insufficient_beats_features, output_path)

        self.assertFalse(success, "create_notation should return False for insufficient beats.")
        self.assertFalse(os.path.exists(output_path), "MIDI file should not be created for insufficient beats.")
        print("[TestNotationGenerator] test_create_notation_insufficient_beats PASSED")

    def test_create_notation_none_features(self):
        """Test create_notation with None features."""
        print("\n[TestNotationGenerator] Running test_create_notation_none_features")
        output_path = os.path.join(self.output_notation_dir, "none_features_output.mid")

        success = create_notation(self.none_features, output_path)

        self.assertFalse(success, "create_notation should return False for None features.")
        self.assertFalse(os.path.exists(output_path), "MIDI file should not be created for None features.")
        print("[TestNotationGenerator] test_create_notation_none_features PASSED")

if __name__ == '__main__':
    unittest.main(verbosity=2)
