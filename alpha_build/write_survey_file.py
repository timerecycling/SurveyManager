import json
import os
import tempfile

from validator import validate_survey_data


# Move a complete file into place without replacing an unapproved destination.
def move_into_place(temporary_filename, filename, *, overwrite):
    if overwrite:
        os.replace(temporary_filename, filename)
    elif os.name == "nt":
        os.rename(temporary_filename, filename)
    else:
        os.link(temporary_filename, filename)


# Write survey JSON atomically.
def write_survey_file(filename, data, *, overwrite=True):
    valid, error = validate_survey_data(data)
    if not valid:
        print(f"Validation error: {error}")
        return False

    temporary_filename = None

    try:
        destination_directory = os.path.dirname(os.path.abspath(filename))
        os.makedirs(destination_directory, exist_ok=True)

        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            dir=destination_directory,
            prefix=".surveytool-",
            suffix=".tmp",
            delete=False,
        ) as survey_file:
            temporary_filename = survey_file.name
            json.dump(data, survey_file, indent=2, allow_nan=False)
            survey_file.write("\n")
            survey_file.flush()

            try:
                os.fsync(survey_file.fileno())
            except OSError:
                pass

        move_into_place(temporary_filename, filename, overwrite=overwrite)
    except PermissionError:
        print(f"Permission denied while writing: {filename}")
        return False
    except (OSError, ValueError, TypeError, RecursionError) as error:
        print(f"Could not write {filename}: {error}")
        return False
    finally:
        if temporary_filename is not None:
            try:
                os.unlink(temporary_filename)
            except OSError:
                pass

    return True
