import os
from copy import deepcopy
from pathlib import Path

from csv_exporter import export_to_csv
from list_data_files import list_data_files, resolve_data_filename
from read_survey_file import read_survey_file
from select_coordinates import select_coordinates
from write_survey_file import write_survey_file


# Save or export selected coordinates.
def save_data(state):
    list_data_files()
    default_filename = state["loaded_filename"]
    if default_filename is None:
        prompt = "File to save (enter a name or path): "
    else:
        prompt = f"File to save (blank to use the name of {default_filename}): "
    filename = input(prompt).strip().strip('"')
    if not filename and default_filename is None:
        print("A filename is required.")
        return state

    print("\nSelect action:")
    print("1. Append to JSON")
    print("2. Write to JSON (replace contents)")
    print("3. Export to CSV")
    mode = input("Select mode (1-3): ").strip()
    if mode not in ("1", "2", "3"):
        print("Invalid mode.")
        return state

    if not filename:
        filename = default_filename
        if mode == "3":
            filename = str(Path(filename).with_suffix(".csv"))

    try:
        path = resolve_data_filename(filename, ".csv" if mode == "3" else ".json")
    except (OSError, ValueError, RuntimeError) as error:
        print(f"Could not resolve {filename}: {error}")
        return state

    selected = select_coordinates(state, 1, "exporting" if mode == "3" else "saving", include_source=True)
    if not selected:
        return state
    if mode == "3":
        export_to_csv([coordinate for _, coordinate in selected], path)
        return state

    try:
        path.stat()
        exists = True
    except FileNotFoundError:
        exists = False
    except OSError as error:
        print(f"Could not inspect {path}: {error}")
        return state

    output_data = {}
    if mode == "1" and exists:
        output_data = read_survey_file(path)
        if output_data is None:
            print("Append cancelled because the existing survey could not be read.")
            return state
    elif mode == "2" and exists:
        print(f"\n--- PREVIEW: Current contents of {path} ---")
        preview = read_survey_file(path)
        if preview is None:
            print("  [Could not preview existing file content]")
        else:
            for name, record in list(preview.items())[:3]:
                print(f"  {name}: {record}")
            if len(preview) > 3:
                print("  ...")
        confirm = input("\nOverwriting this file. Proceed? (y/n): ").strip().lower()
        if confirm not in ("y", "yes"):
            print("Operation cancelled.")
            return state

    orders = {coordinate["order"] for coordinate in output_data.values()}
    next_order = max(orders, default=0) + 1
    selected_sources = {}
    for source, coordinate in selected:
        name = coordinate["coordname"]
        if name in output_data:
            previous = output_data[name]
            if name not in selected_sources and previous == coordinate:
                selected_sources[name] = source
                continue
            previous_source = selected_sources.get(name, "Destination file")
            print(f"Name conflict for {name!r}: {source} and {previous_source}.")
            print(f"  {source}: ({coordinate['latitude']}, {coordinate['longitude']})")
            print(f"  {previous_source}: ({previous['latitude']}, {previous['longitude']})")
            choice = input("Skip incoming, replace existing, or cancel save (s/r/c)? ").strip().lower()
            if choice in ("s", "skip"):
                continue
            if choice not in ("r", "replace"):
                print("Save cancelled.")
                return state
            order = previous["order"]
        else:
            order = coordinate["order"]
            if order in orders:
                order = next_order
            orders.add(order)
            next_order = max(next_order, order + 1)

        output_data[name] = dict(coordinate, order=order)
        selected_sources[name] = source

    saving_loaded = (
        default_filename is not None
        and os.path.normcase(str(path)) == os.path.normcase(default_filename)
    )
    if saving_loaded:
        if state["loaded_dirty"] and any(
            output_data.get(name) != coordinate
            for name, coordinate in state["file_data"].items()
        ):
            confirm = input("This save will discard changes or records from the loaded survey. Proceed? (y/n): ")
            if confirm.strip().lower() not in ("y", "yes"):
                print("Save cancelled.")
                return state
        # Copy nested fields to keep the datasets independent.
        try:
            output_data = deepcopy(output_data)
        except RecursionError as error:
            print(f"Could not prepare {path} for saving: {error}")
            return state

    if write_survey_file(path, output_data, overwrite=exists):
        if saving_loaded:
            state["file_data"] = output_data
            state["loaded_dirty"] = False
        print(f"Successfully saved to {path}")

    return state
