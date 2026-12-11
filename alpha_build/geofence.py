import base64
import math
import os
import time
import webbrowser
from http.client import HTTPException
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from select_coordinates import select_coordinates

try:
    import tkinter as tk
except ImportError:
    tk = None


# Display a polygon over OpenStreetMap tiles.
def geofence(state):
    coordinates = select_coordinates(state, 3, "geofence mapping")

    if len(coordinates) < 3:
        return

    if tk is None:
        print("Geofence mapping requires Tkinter.")
        return

    try:
        root = tk.Tk()
    except tk.TclError as error:
        print(f"Could not open the geofence display: {error}")
        return

    try:
        _draw_geofence(root, coordinates)
    except tk.TclError as error:
        print(f"Could not display the geofence: {error}")
    finally:
        # The window may already be closed.
        try:
            root.destroy()
        except tk.TclError:
            pass


def _draw_geofence(root, coordinates):
    reference_longitude = coordinates[0]["longitude"]
    zoom = 18
    tile_left = 0
    tile_top = 0
    tile_right = 0
    tile_bottom = 0
    point_pixels = []

    # Choose the highest zoom needing at most 16 tiles.
    while zoom >= 0:
        world_size = 256 * (2**zoom)
        point_pixels = []

        for coordinate in coordinates:
            latitude = max(
                -85.05112878,
                min(85.05112878, coordinate["latitude"]),
            )
            latitude_radians = math.radians(latitude)
            longitude = reference_longitude + math.remainder(
                coordinate["longitude"] - reference_longitude, 360
            )
            pixel_x = (longitude + 180) / 360 * world_size
            pixel_y = (
                1
                - math.log(
                    math.tan(latitude_radians)
                    + 1 / math.cos(latitude_radians)
                )
                / math.pi
            ) / 2 * world_size
            pixel_y = max(0, min(world_size - 1, pixel_y))
            point_pixels.append((pixel_x, pixel_y))

        minimum_x = min(point[0] for point in point_pixels) - 128
        maximum_x = max(point[0] for point in point_pixels) + 128
        minimum_y = min(point[1] for point in point_pixels) - 128
        maximum_y = max(point[1] for point in point_pixels) + 128
        tile_count = 2**zoom
        tile_left = int(minimum_x // 256)
        tile_right = int(maximum_x // 256)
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

    # Reuse cached tiles until they expire.
    for tile_y in range(tile_top, tile_bottom + 1):
        for tile_x in range(tile_left, tile_right + 1):
            tile_filename = None
            expiry_filename = None
            tile_image = None
            wrapped_x = tile_x % (2**zoom)

            if cache_directory is not None:
                tile_filename = os.path.join(
                    cache_directory,
                    f"{zoom}_{wrapped_x}_{tile_y}.png",
                )
                expiry_filename = tile_filename + ".expires"

                if os.path.exists(tile_filename) and os.path.exists(expiry_filename):
                    try:
                        with open(expiry_filename, "r", encoding="utf-8") as expiry_file:
                            expiration = float(expiry_file.read())

                        if time.time() < expiration:
                            with open(tile_filename, "rb") as cached_tile:
                                encoded_tile = base64.b64encode(cached_tile.read())
                            tile_image = tk.PhotoImage(master=root, data=encoded_tile, format="png")
                    except (OSError, ValueError, tk.TclError) as error:
                        print(f"Could not read a cached map tile: {error}")

            if tile_image is None:
                tile_url = (
                    "https://tile.openstreetmap.org/"
                    f"{zoom}/{wrapped_x}/{tile_y}.png"
                )
                request = Request(
                    tile_url,
                    headers={
                        "User-Agent": "SurveyTool/0.1 (OpenStreetMap tile viewer)"
                    },
                )

                try:
                    with urlopen(request, timeout=15) as response:
                        if response.headers.get("Content-Type", "").split(";")[0].strip().lower() != "image/png":
                            print("The map service returned a non-PNG tile.")
                            return

                        tile_bytes = response.read()
                        cache_control = response.headers.get("Cache-Control", "")
                except HTTPError as error:
                    print(f"OpenStreetMap returned HTTP {error.code}: {error.reason}")
                    return
                except URLError as error:
                    print(f"Could not reach OpenStreetMap: {error.reason}")
                    return
                except TimeoutError:
                    print("The OpenStreetMap tile request timed out.")
                    return

                except (OSError, HTTPException) as error:
                    print(f"Could not download an OpenStreetMap tile: {error}")
                    return

                try:
                    encoded_tile = base64.b64encode(tile_bytes)
                    tile_image = tk.PhotoImage(master=root, data=encoded_tile, format="png")
                except tk.TclError as error:
                    print(f"Could not decode an OpenStreetMap tile: {error}")
                    return

                if cache_directory is not None:
                    expiration = time.time() + 86400

                    for directive in cache_control.split(","):
                        directive = directive.strip()

                        if directive.startswith("max-age="):
                            try:
                                max_age = int(directive.split("=", 1)[1])
                                expiration = time.time() + max_age
                            except (ValueError, OverflowError):
                                pass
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
        min(380, canvas_width - 4),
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
    root.mainloop()
