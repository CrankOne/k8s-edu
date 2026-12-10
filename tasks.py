import io
import logging
import socket
import time

from PIL import Image

log = logging.getLogger(__name__)


def mandelbrot(c: complex, max_iter: int) -> int:
    z = 0j
    for i in range(max_iter):
        z = z*z + c
        if z.real*z.real + z.imag*z.imag > 4:
            return i
    return max_iter


def render_tile(
    x0: float,
    y0: float,
    dx: float,
    dy: float,
    width: int,
    height: int,
    max_iter: int,
) -> dict:
    started = time.monotonic()
    hostname = socket.gethostname()

    log.info("Rendering tile at (%f, %f) on %s",
             x0, y0, hostname)

    pixels = bytearray(width * height)

    for iy in range(height):
        for ix in range(width):
            c = complex(x0 + ix*dx, y0 + iy*dy)
            n = mandelbrot(c, max_iter)
            pixels[iy*width + ix] = (
                0 if n == max_iter else 1 + n % 255
            )

    image = Image.frombytes("L", (width, height), bytes(pixels))

    buf = io.BytesIO()
    image.save(buf, format="PNG")

    elapsed = time.monotonic() - started
    log.info("Tile completed in %.2f seconds", elapsed)

    return {
        "hostname": hostname,
        "elapsed": elapsed,
        "png": buf.getvalue(),
    }
