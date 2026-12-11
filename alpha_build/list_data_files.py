from pathlib import Path


DATA_DIRECTORY = Path(__file__).resolve().parents[1] / "data"
SAMPLE_FILE = Path(__file__).resolve().with_name("coordinates.json")


# Resolve bare filenames in the project data directory.
def resolve_data_filename(filename, extension):
    path = Path(filename)
    if not path.name or "\x00" in filename:
        raise ValueError("Enter a valid filename.")
    bare_name = path.name == filename
    if not path.suffix:
        path = path.with_suffix(extension)
    elif path.suffix.lower() != extension:
        raise ValueError(f"Use a {extension} filename.")
    if bare_name:
        path = DATA_DIRECTORY / path
    path = path.resolve()
    if path.suffix.lower() != extension:
        raise ValueError(f"The destination must resolve to a {extension} file.")
    return path


# List survey and export files.
def list_data_files(extension=None):
    print("\nExisting files in data:")
    try:
        filenames = sorted(
            path.name
            for path in DATA_DIRECTORY.iterdir()
            if path.is_file()
            and path.suffix.lower() in (".json", ".csv")
            and (extension is None or path.suffix.lower() == extension)
        )
    except FileNotFoundError:
        filenames = []
    except OSError as error:
        print(f"Could not list files in {DATA_DIRECTORY}: {error}")
        return None

    for filename in filenames:
        print(f"- {filename}")
    if not filenames:
        print("(none)")

    return DATA_DIRECTORY
