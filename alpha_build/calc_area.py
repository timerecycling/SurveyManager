import math

from select_coordinates import select_coordinates


# Estimate area on a sphere.
def spherical_area(coordinates):
    if len(coordinates) < 3:
        return None

    earth_radius_meters = 6371008.8
    points = [
        (coordinate["latitude"], math.remainder(coordinate["longitude"], 360))
        for coordinate in coordinates
    ]
    latitude_origin = points[0][0]
    latitude_origin_sine = math.sin(math.radians(latitude_origin))
    relative_longitude = 0
    area_terms = []
    planar_terms = []

    for (first_lat, first_lon), (second_lat, second_lon) in zip(points, points[1:] + points[:1]):
        longitude_difference = math.remainder(second_lon - first_lon, 360)
        if abs(longitude_difference) == 180:
            return None
        next_longitude = relative_longitude + longitude_difference
        planar_terms.append(
            relative_longitude * (second_lat - latitude_origin)
            - next_longitude * (first_lat - latitude_origin)
        )

        # Subtract a baseline to reduce cancellation.
        sine_sum = (
            (math.sin(math.radians(first_lat)) - latitude_origin_sine)
            + (math.sin(math.radians(second_lat)) - latitude_origin_sine)
        )
        area_terms.append(math.radians(longitude_difference) * sine_sum)
        relative_longitude = next_longitude

    # Reject polygons that wind around a pole.
    if abs(relative_longitude) > 180:
        return None
    planar_area = abs(math.fsum(planar_terms))
    if planar_area <= 1e-12 * math.fsum(abs(term) for term in planar_terms):
        return None

    area = abs(math.fsum(area_terms)) * earth_radius_meters**2 / 2
    if not 0 < area <= 2 * math.pi * earth_radius_meters**2:
        return None
    return area


# Display the selected polygon's area.
def calc_area(state):
    coordinates = select_coordinates(state, 3, "area calculation")
    if len(coordinates) < 3:
        return None

    area = spherical_area(coordinates)
    if area is None:
        print("The selected points form a degenerate or unsupported polygon.")
        return None

    if area >= 1000000:
        print(f"Area: {area / 1000000:.3f} km^2")
    else:
        print(f"Area: {area:.2f} m^2")

    return area
