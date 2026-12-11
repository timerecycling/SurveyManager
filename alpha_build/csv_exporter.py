import csv
import os
import tempfile

from list_data_files import resolve_data_filename
from write_survey_file import move_into_place


# Write coordinates to CSV after overwrite confirmation.
def export_to_csv(coordinates, filename):
    if not coordinates:
        print("No coordinates provided to export.")
        return False

    temporary_filename = None
    overwrite = False
    try:
        path = resolve_data_filename(str(filename), ".csv")
        try:
            path.stat()
        except FileNotFoundError:
            pass
        else:
            confirm = input(f"Overwrite {path}? (y/n): ").strip().lower()
            if confirm not in ("y", "yes"):
                print("Export cancelled.")
                return False
            overwrite = True

        path.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            newline="",
            dir=path.parent,
            prefix=".surveytool-",
            suffix=".tmp",
            delete=False,
        ) as output_file:
            temporary_filename = output_file.name
            keys = ["coordname", "latitude", "longitude", "order"]
            writer = csv.DictWriter(output_file, fieldnames=keys, extrasaction="ignore")
            writer.writeheader()
            writer.writerows(coordinates)

        move_into_place(temporary_filename, path, overwrite=overwrite)
    except (OSError, ValueError, TypeError, RuntimeError, csv.Error) as error:
        print(f"Failed to export CSV: {error}")
        return False
    finally:
        if temporary_filename is not None:
            try:
                os.unlink(temporary_filename)
            except OSError:
                pass

    print(f"Successfully exported {len(coordinates)} coordinates to {path}")
    return True
