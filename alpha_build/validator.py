# Apply the shared coordinate naming rules.
def valid_coordinate_name(name):
    return (
        isinstance(name, str) and bool(name)
        and name.isprintable()
        and name == name.strip()
        and name != "0"
        and "," not in name
    )


# Check coordinate bounds without converting large integers.
def valid_degrees(value, limit):
    return (
        isinstance(value, (int, float))
        and not isinstance(value, bool)
        and -limit <= value <= limit
    )


# Validate decimal-degree coordinate records.
def validate_survey_data(data):
    if not isinstance(data, dict):
        return False, "A survey file must contain a JSON object."

    required = ("coordname", "latitude", "longitude", "order")
    for name, coordinate in data.items():
        if not valid_coordinate_name(name):
            return False, f"Invalid coordinate name: {name!r}."
        if not isinstance(coordinate, dict):
            return False, f"Record {name!r} must be an object."

        missing = [field for field in required if field not in coordinate]
        if missing:
            return False, f"Record {name!r} is missing: {', '.join(missing)}."
        if coordinate["coordname"] != name:
            return False, f"Coordinate key and coordname must match for {name!r}."
        if not valid_degrees(coordinate["latitude"], 90):
            return False, f"Latitude for {name!r} must be a number between -90 and 90."
        if not valid_degrees(coordinate["longitude"], 180):
            return False, f"Longitude for {name!r} must be a number between -180 and 180."
        if type(coordinate["order"]) is not int:
            return False, f"Order for {name!r} must be an integer."

    return True, ""
