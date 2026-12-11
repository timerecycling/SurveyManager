from pathlib import Path

from list_data_files import DATA_DIRECTORY, SAMPLE_FILE, list_data_files, resolve_data_filename
from read_survey_file import read_survey_file


# Read a survey without changing session state.
def load_data(filename=None):
    if filename is None:
        list_data_files(".json")
        print(f"Sample survey: {SAMPLE_FILE}")
        filename = input("File to load (enter a filename or path): ").strip().strip('"')

    if not filename:
        print("A filename or path is required.")
        return None, None

    try:
        path = resolve_data_filename(str(filename), ".json")
        # Fall back to the bundled sample.
        if Path(filename).name == str(filename) and path == DATA_DIRECTORY / SAMPLE_FILE.name:
            try:
                path.stat()
            except FileNotFoundError:
                path = SAMPLE_FILE
    except (OSError, ValueError, RuntimeError) as error:
        print(f"Could not resolve {filename}: {error}")
        return None, None

    coordinates = read_survey_file(path)
    if coordinates is None:
        return None, None

    return coordinates, str(path)


# Replace the loaded survey after checking for unsaved edits.
def load_into_state(state):
    data, filename = load_data()
    if data is None:
        return
    if state["loaded_dirty"]:
        confirm = input("Discard unsaved changes to the loaded survey? (y/n): ")
        if confirm.strip().lower() not in ("y", "yes"):
            print("Load cancelled.")
            return

    state["file_data"] = data
    state["loaded_filename"] = filename
    state["loaded_dirty"] = False
    label = "coordinate" if len(data) == 1 else "coordinates"
    print(f"Successfully loaded {len(data)} {label} from {filename}.")
