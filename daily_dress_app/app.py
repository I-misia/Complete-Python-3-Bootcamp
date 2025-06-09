import json
import datetime
import os

DATA_FILE = "daily_dress_app/dress_log.json"

def load_data():
    if not os.path.exists(DATA_FILE):
        return []
    try:
        with open(DATA_FILE, "r") as f:
            return json.load(f)
    except json.JSONDecodeError:
        return []

def save_data(data):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=4)

def record_dress():
    print("\nRecord Today's Dress")
    date_str = input("Enter date (YYYY-MM-DD, leave blank for today): ")
    if not date_str:
        date = datetime.date.today()
    else:
        try:
            date = datetime.datetime.strptime(date_str, "%Y-%m-%d").date()
        except ValueError:
            print("Invalid date format. Please use YYYY-MM-DD.")
            return

    description = input("Describe your outfit: ")
    notes = input("Any additional notes (e.g., occasion, weather): ")

    entries = load_data()
    entries.append({
        "date": date.isoformat(),
        "description": description,
        "notes": notes
    })
    save_data(entries)
    print("Dress recorded successfully!")

def view_entries():
    print("\nView Recorded Outfits")
    entries = load_data()
    if not entries:
        print("No entries found.")
        return

    for i, entry in enumerate(entries):
        print(f"\n--- Entry {i+1} ---")
        print(f"Date: {entry['date']}")
        print(f"Description: {entry['description']}")
        print(f"Notes: {entry['notes']}")

def main():
    while True:
        print("\nDaily Dress Logger")
        print("1. Record Today's Dress")
        print("2. View Recorded Outfits")
        print("3. Exit")
        choice = input("Enter your choice: ")

        if choice == '1':
            record_dress()
        elif choice == '2':
            view_entries()
        elif choice == '3':
            print("Exiting. Goodbye!")
            break
        else:
            print("Invalid choice. Please try again.")

if __name__ == "__main__":
    # Ensure the data file directory exists
    os.makedirs(os.path.dirname(DATA_FILE), exist_ok=True)
    main()
