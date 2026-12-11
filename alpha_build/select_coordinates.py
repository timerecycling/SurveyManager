# Select coordinates in traversal order.
def select_coordinates(state, minimum, purpose, *, include_source=False):
    while True:
        print(f"\nSelect coordinates for {purpose}:")
        print("1. Session memory")
        print("2. Loaded file")
        print("3. Both")
        source_choice = input("Source (1-3, 0 to cancel): ").strip()

        if source_choice == "0":
            return []
        if source_choice == "1":
            sources = ("memory",)
        elif source_choice == "2":
            sources = ("file_data",)
        elif source_choice == "3":
            sources = ("file_data", "memory")
        else:
            print("Choose 1, 2, or 3.")
            continue
        break

    labels = {"memory": "Memory", "file_data": "Loaded"}
    entries = [
        (labels[source], coordinate)
        for source in sources
        for coordinate in state[source].values()
    ]
    if len(entries) < minimum:
        print(f"Need at least {minimum} coordinate(s) for {purpose}. This source has {len(entries)}.")
        return []

    # Break order ties in favor of loaded entries.
    entries.sort(key=lambda entry: entry[1]["order"])
    for index, (source, coordinate) in enumerate(entries, 1):
        print(
            f"{index}. [{source}] {coordinate['coordname']} "
            f"({coordinate['latitude']}, {coordinate['longitude']}) "
            f"order {coordinate['order']}"
        )

    while True:
        selection = input(
            "Coordinate numbers, ranges, or 'all' (blank for all, 0 to cancel): "
        ).strip().lower()
        if selection == "0":
            return []
        if selection in ("", "all"):
            selected = entries
            break

        indexes = {}
        try:
            for value in selection.split(","):
                start_text, separator, end_text = value.partition("-")
                start = int(start_text)
                end = int(end_text) if separator else start
                if not 1 <= start <= end <= len(entries):
                    raise ValueError
                for index in range(start - 1, end):
                    indexes[index] = None
        except ValueError:
            print("Enter numbers or ranges within the displayed list.")
            continue

        if len(indexes) < minimum:
            print(f"Select at least {minimum} coordinate(s).")
            continue

        selected = [entries[index] for index in indexes]
        break

    if include_source:
        return selected
    return [coordinate for _, coordinate in selected]
