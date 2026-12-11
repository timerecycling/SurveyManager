import json
import math

from validator import validate_survey_data


# Reject duplicate keys while parsing JSON objects.
def _reject_duplicate_keys(pairs):
    data = {}

    for key, value in pairs:
        if key in data:
            raise ValueError(f"Duplicate JSON key: {key!r}")

        data[key] = value

    return data


# Reject non-finite JSON numbers.
def _finite_number(text):
    number = float(text)
    if not math.isfinite(number):
        raise ValueError(f"Non-finite JSON number: {text}")
    return number


# Read and validate a JSON survey.
def read_survey_file(filename):
    try:
        with open(filename, "r", encoding="utf-8") as survey_file:
            data = json.load(
                survey_file,
                object_pairs_hook=_reject_duplicate_keys,
                parse_constant=_finite_number,
                parse_float=_finite_number,
            )
    except FileNotFoundError:
        print(f"File not found: {filename}")
        return None
    except UnicodeDecodeError as error:
        print(f"Could not decode {filename} as UTF-8: {error}")
        return None
    except (ValueError, RecursionError) as error:
        print(f"Invalid JSON in {filename}: {error}")
        return None
    except OSError as error:
        print(f"Could not read {filename}: {error}")
        return None

    valid, error = validate_survey_data(data)
    if not valid:
        print(f"Invalid survey data in {filename}: {error}")
        return None

    for coordinate in data.values():
        coordinate["latitude"] = float(coordinate["latitude"])
        coordinate["longitude"] = float(coordinate["longitude"])

    return data
