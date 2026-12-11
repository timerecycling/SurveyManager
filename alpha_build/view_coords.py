from select_coordinates import select_coordinates


# Display the selected coordinates.
def view_coords(state):
    entries = select_coordinates(state, 1, "viewing", include_source=True)
    if not entries:
        return

    label = "coordinate" if len(entries) == 1 else "coordinates"
    print(f"\nDisplaying {len(entries)} {label}.")
    name_width = max(16, max(len(coordinate["coordname"]) for _, coordinate in entries))
    print(f"{'Source':<8} {'Coordinate':<{name_width}} {'Latitude':>12} {'Longitude':>12} {'Order':>8}")
    print("-" * (name_width + 44))

    for source, coordinate in entries:
        print(
            f"{source:<8} {coordinate['coordname']:<{name_width}} "
            f"{coordinate['latitude']:>12.6f} {coordinate['longitude']:>12.6f} "
            f"{coordinate['order']:>8}"
        )
