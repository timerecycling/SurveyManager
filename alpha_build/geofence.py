import base64
import math
import os
import time
import tkinter as tk
import webbrowser
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from survey_tool.select_coordinates import select_coordinates


def geofence(state):
    """Display selected coordinates over OpenStreetMap tiles."""
    coordinates = select_coordinates(state, 3, "geofence mapping")

    if len(coordinates) < 3:
        return

    zoom = 18
    tile_left = 0
    tile_top = 0
    tile_right = 0
    tile_bottom = 0
    point_pixels = []

    # Find the closest zoom level that keeps the request to at most 16 tiles.
    while zoom >= 0:
        world_size = 256 * (2**zoom)
        point_pixels = []

        for coordinate in coordinates:
            latitude = max(
                -85.05112878,
                min(85.05112878, coordinate["latitude"]),
            )
            latitude_radians = math.radians(latitude)
            pixel_x = (
                (coordinate["longitude"] + 180) / 360 * world_size
            )
            pixel_y = (
                1
                - math.log(
                    math.tan(latitude_radians)
                    + 1 / math.cos(latitude_radians)
                )
                / math.pi
            ) / 2 * world_size
            point_pixels.append((pixel_x, pixel_y))

        minimum_x = min(point[0] for point in point_pixels) - 128
        maximum_x = max(point[0] for point in point_pixels) + 128
        minimum_y = min(point[1] for point in point_pixels) - 128
        maximum_y = max(point[1] for point in point_pixels) + 128
        tile_count = 2**zoom
        tile_left = max(0, int(minimum_x // 256))
        tile_right = min(tile_count - 1, int(maximum_x // 256))
        tile_top = max(0, int(minimum_y // 256))
        tile_bottom = min(tile_count - 1, int(maximum_y // 256))
        visible_tile_count = (
            (tile_right - tile_left + 1) * (tile_bottom - tile_top + 1)
        )

        if visible_tile_count <= 16:
            break

        zoom -= 1

    cache_directory = os.path.join(
        os.path.expanduser("~"),
        ".surveytool",
        "osm_tiles",
    )

    try:
        os.makedirs(cache_directory, exist_ok=True)
    except OSError as error:
        print(f"Could not create the OpenStreetMap tile cache: {error}")
        cache_directory = None

    root = tk.Tk()
    root.title("Survey geofence - OpenStreetMap")
    canvas_width = (tile_right - tile_left + 1) * 256
    canvas_height = (tile_bottom - tile_top + 1) * 256
    canvas = tk.Canvas(
        root,
        width=canvas_width,
        height=canvas_height,
        background="white",
    )
    canvas.pack()
    tile_images = []

    # Draw each required tile once, reusing cached tiles when their TTL is valid.
    for tile_y in range(tile_top, tile_bottom + 1):
        for tile_x in range(tile_left, tile_right + 1):
            tile_filename = None
            expiry_filename = None
            tile_bytes = None

            if cache_directory is not None:
                tile_filename = os.path.join(
                    cache_directory,
                    f"{zoom}_{tile_x}_{tile_y}.png",
                )
                expiry_filename = tile_filename + ".expires"

                if os.path.exists(tile_filename) and os.path.exists(expiry_filename):
                    try:
                        with open(expiry_filename, "r", encoding="utf-8") as expiry_file:
                            expiration = float(expiry_file.read())

                        if time.time() < expiration:
                            with open(tile_filename, "rb") as cached_tile:
                                tile_bytes = cached_tile.read()
                    except (OSError, ValueError) as error:
                        print(f"Could not read a cached map tile: {error}")

            if tile_bytes is None:
                tile_url = (
                    "https://tile.openstreetmap.org/"
                    f"{zoom}/{tile_x}/{tile_y}.png"
                )
                request = Request(
                    tile_url,
                    headers={
                        "User-Agent": "SurveyTool/0.1 (OpenStreetMap tile viewer)"
                    },
                )

                try:
                    with urlopen(request, timeout=15) as response:
                        if response.headers.get("Content-Type", "").split(";")[0] != "image/png":
                            print("The map service returned a non-PNG tile.")
                            root.destroy()
                            return

                        tile_bytes = response.read()
                        cache_control = response.headers.get("Cache-Control", "")
                except HTTPError as error:
                    print(f"OpenStreetMap returned HTTP {error.code}: {error.reason}")
                    root.destroy()
                    return
                except URLError as error:
                    print(f"Could not reach OpenStreetMap: {error.reason}")
                    root.destroy()
                    return
                except TimeoutError:
                    print("The OpenStreetMap tile request timed out.")
                    root.destroy()
                    return

                if cache_directory is not None:
                    expiration = time.time() + 86400

                    for directive in cache_control.split(","):
                        directive = directive.strip()

                        if directive.startswith("max-age="):
                            try:
                                max_age = int(directive.split("=", 1)[1])
                            except ValueError:
                                max_age = 0

                            expiration = time.time() + max_age
                            break

                    try:
                        with open(tile_filename, "wb") as tile_file:
                            tile_file.write(tile_bytes)

                        with open(
                            expiry_filename,
                            "w",
                            encoding="utf-8",
                        ) as expiry_file:
                            expiry_file.write(str(expiration))
                    except OSError as error:
                        print(f"Could not cache an OpenStreetMap tile: {error}")

            encoded_tile = base64.b64encode(tile_bytes).decode("ascii")
            tile_image = tk.PhotoImage(data=encoded_tile)
            tile_images.append(tile_image)
            canvas.create_image(
                (tile_x - tile_left) * 256,
                (tile_y - tile_top) * 256,
                anchor="nw",
                image=tile_image,
            )

    polygon_points = []

    for pixel_x, pixel_y in point_pixels:
        polygon_points.append(pixel_x - tile_left * 256)
        polygon_points.append(pixel_y - tile_top * 256)

    canvas.create_polygon(
        polygon_points,
        fill="#00aa00",
        stipple="gray50",
        outline="#cc0000",
        width=3,
    )

    attribution = "© OpenStreetMap contributors"
    canvas.create_rectangle(
        4,
        canvas_height - 26,
        215,
        canvas_height - 4,
        fill="white",
        outline="white",
    )
    canvas.create_text(
        8,
        canvas_height - 15,
        anchor="w",
        text=attribution + " (click for copyright information)",
        fill="black",
        tags=("osm_attribution",),
    )
    canvas.tag_bind(
        "osm_attribution",
        "<Button-1>",
        lambda event: webbrowser.open(
            "https://www.openstreetmap.org/copyright"
        ),
    )
    root._survey_tool_tile_images = tile_images
    root.mainloop()
