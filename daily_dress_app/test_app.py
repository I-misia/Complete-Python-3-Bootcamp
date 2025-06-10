import unittest
import os
import json
import datetime
from unittest.mock import patch
from io import StringIO # Required for Python 3

# Add the parent directory to the Python path to allow module import
import sys
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from daily_dress_app import app # Assuming app.py is in daily_dress_app

class TestDressApp(unittest.TestCase):

    TEST_DATA_FILE = "daily_dress_app/test_dress_log.json"

    def setUp(self):
        # Use a separate test data file
        app.DATA_FILE = self.TEST_DATA_FILE
        # Ensure a clean state before each test
        if os.path.exists(self.TEST_DATA_FILE):
            os.remove(self.TEST_DATA_FILE)
        # Create the directory if it doesn't exist
        os.makedirs(os.path.dirname(self.TEST_DATA_FILE), exist_ok=True)


    def tearDown(self):
        # Clean up the test data file after each test
        if os.path.exists(self.TEST_DATA_FILE):
            os.remove(self.TEST_DATA_FILE)
        # Restore original DATA_FILE path if needed for other tests or modules
        # For this standalone test suite, it might not be strictly necessary
        # but good practice if app.DATA_FILE was used elsewhere.
        # app.DATA_FILE = "daily_dress_app/dress_log.json"


    def test_load_data_no_file(self):
        data = app.load_data()
        self.assertEqual(data, [])

    def test_save_and_load_data(self):
        test_entry = {"date": "2023-01-01", "description": "Test outfit", "notes": "Test notes"}
        app.save_data([test_entry])
        loaded_data = app.load_data()
        self.assertEqual(len(loaded_data), 1)
        self.assertEqual(loaded_data[0]["description"], "Test outfit")

    @patch('builtins.input')
    def test_record_dress_today(self, mock_input):
        # Simulate user input: blank for date (today), description, notes
        mock_input.side_effect = ["", "Blue jeans and T-shirt", "Casual day"]

        app.record_dress()

        entries = app.load_data()
        self.assertEqual(len(entries), 1)
        today_iso = datetime.date.today().isoformat()
        self.assertEqual(entries[0]['date'], today_iso)
        self.assertEqual(entries[0]['description'], "Blue jeans and T-shirt")
        self.assertEqual(entries[0]['notes'], "Casual day")

    @patch('builtins.input')
    def test_record_dress_specific_date(self, mock_input):
        # Simulate user input: specific date, description, notes
        mock_input.side_effect = ["2023-10-26", "Raincoat and boots", "Rainy weather"]

        app.record_dress()

        entries = app.load_data()
        self.assertEqual(len(entries), 1)
        self.assertEqual(entries[0]['date'], "2023-10-26")
        self.assertEqual(entries[0]['description'], "Raincoat and boots")

    def test_view_entries_no_data(self):
        with patch('sys.stdout', new_callable=StringIO) as mock_stdout:
            app.view_entries()
            self.assertIn("No entries found.", mock_stdout.getvalue())

    def test_view_entries_with_data(self):
        app.save_data([
            {"date": "2023-10-25", "description": "Outfit 1", "notes": "Note 1"},
            {"date": "2023-10-26", "description": "Outfit 2", "notes": "Note 2"}
        ])
        with patch('sys.stdout', new_callable=StringIO) as mock_stdout:
            app.view_entries()
            output = mock_stdout.getvalue()
            self.assertIn("Date: 2023-10-25", output)
            self.assertIn("Description: Outfit 1", output)
            self.assertIn("Date: 2023-10-26", output)
            self.assertIn("Description: Outfit 2", output)

    @patch('builtins.input', side_effect=['3', '4']) # Enter '3' then '4' to exit
    # No longer mocking app.suggest_outfit directly here, will test its behavior separately
    def test_main_suggest_outfit_call(self, mock_input):
        with patch('sys.stdout', new_callable=StringIO) as mock_stdout:
            # We also need to patch random.choice if suggest_outfit is called and there's data
            # For this test, let's assume no data, so random.choice isn't called.
            # Or, ensure data is present and mock random.choice.
            # For simplicity here, we rely on other tests for suggest_outfit's detailed behavior.
            # The main goal of *this* test is that main calls *something* for option '3'.
            # To avoid errors if data exists, we can mock random.choice globally for this test.
            with patch('random.choice', return_value={"date": "mock", "description": "mock", "notes": "mock"}):
                 app.main()
        # Check that the menu was displayed, suggest outfit output, and then exit message
        self.assertIn("3. Suggest an Outfit", mock_stdout.getvalue())
        self.assertIn("Suggest an Outfit", mock_stdout.getvalue()) # Check for the header of the suggest_outfit function
        self.assertIn("Exiting. Goodbye!", mock_stdout.getvalue())


    def test_suggest_outfit_no_entries(self):
        with patch('sys.stdout', new_callable=StringIO) as mock_stdout:
            app.suggest_outfit()
        self.assertIn("No outfits logged yet to make a suggestion.", mock_stdout.getvalue())

    @patch('random.choice')
    def test_suggest_outfit_with_entries(self, mock_random_choice):
        entry1 = {"date": "2023-01-01", "description": "Outfit A", "notes": "Note A"}
        entry2 = {"date": "2023-01-02", "description": "Outfit B", "notes": "Note B"}
        app.save_data([entry1, entry2])

        # Configure random.choice to return the first entry
        mock_random_choice.return_value = entry1

        with patch('sys.stdout', new_callable=StringIO) as mock_stdout:
            app.suggest_outfit()

        output = mock_stdout.getvalue()
        self.assertIn("--- Your Outfit Suggestion ---", output)
        self.assertIn(f"Date Originally Worn: {entry1['date']}", output)
        self.assertIn(f"Description: {entry1['description']}", output)
        self.assertIn(f"Notes: {entry1['notes']}", output)
        mock_random_choice.assert_called_once_with([entry1, entry2])


    @patch('builtins.input', side_effect=['4']) # Select Exit
    def test_main_exit_option(self, mock_input):
        with patch('sys.stdout', new_callable=StringIO) as mock_stdout:
            app.main()
        self.assertIn("Exiting. Goodbye!", mock_stdout.getvalue())
        # Verify that the loop terminated and didn't ask for input again
        self.assertEqual(mock_input.call_count, 1)

    @patch('builtins.input', side_effect=['5', '4']) # Invalid choice '5', then '4' to exit
    def test_main_invalid_choice(self, mock_input):
        with patch('sys.stdout', new_callable=StringIO) as mock_stdout:
            app.main()
        self.assertIn("Invalid choice. Please try again.", mock_stdout.getvalue())
        self.assertIn("Exiting. Goodbye!", mock_stdout.getvalue()) # Ensure it eventually exits

if __name__ == "__main__":
    unittest.main()
