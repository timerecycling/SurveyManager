from validator import valid_coordinate_name, valid_degrees


# Edit coordinates in the selected dataset.
def input_coords(state):
    print("1. Session memory")
    print("2. Loaded file")
    source = input("Edit which source (1-2, 0 to cancel)? ").strip()
    if source == "1":
        dataset = state["memory"]
        label = "session memory"
    elif source == "2":
        if state["loaded_filename"] is None:
            print("Load a JSON file before editing loaded coordinates.")
            return state
        dataset = state["file_data"]
        label = "loaded data"
    else:
        if source != "0":
            print("Choose 1 or 2.")
        return state

    print("Enter coordinate names and decimal-degree coordinates.")
    print("Enter 0 as the coordinate name when you are finished.")

    while True:
        coordname = input("Coordinate name: ").strip()

        if coordname == "0":
            break
        if not valid_coordinate_name(coordname):
            print("Enter a non-blank name without commas or control characters.")
            continue

        existing = dataset.get(coordname)
        if existing is not None:
            update = input(f"Update existing coordinate {coordname}? (y/n): ").strip().lower()
            if update not in ("y", "yes"):
                print(f"Keeping existing coordinate {coordname}.")
                continue
            order = existing["order"]
        else:
            order = max((coordinate["order"] for coordinate in dataset.values()), default=0)
            order = max(0, order) + 1
            try:
                str(order)
            except ValueError:
                print("The existing order is too large to assign the next coordinate number.")
                return state

        record = dict(existing) if existing is not None else {}
        for field, limit in (("latitude", 90), ("longitude", 180)):
            while True:
                text = input(f"{field.capitalize()} (-{limit} to {limit}): ").strip()
                try:
                    value = float(text)
                except (ValueError, OverflowError):
                    print(f"Enter a valid number for {field}.")
                    continue
                if not valid_degrees(value, limit):
                    print(f"{field.capitalize()} must be between -{limit} and {limit}.")
                    continue
                record[field] = value
                break

        record.update(coordname=coordname, order=order)
        dataset[coordname] = record
        if source == "2" and record != existing:
            state["loaded_dirty"] = True

        action = "updated" if existing is not None else "added"
        print(f"Successfully {action} {coordname} in {label}.")

    return state
