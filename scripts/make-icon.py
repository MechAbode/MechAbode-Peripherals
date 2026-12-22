"""Create a small, source-controlled ICO without third-party image libraries."""
from __future__ import annotations

import math
import struct
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SIZE = 256
SCALE = 2
N = SIZE * SCALE


def rounded_rect(x: float, y: float, left: float, top: float, right: float,
                 bottom: float, radius: float) -> float:
    qx = abs(x - (left + right) / 2) - (right - left) / 2 + radius
    qy = abs(y - (top + bottom) / 2) - (bottom - top) / 2 + radius
    return min(max(qx, qy), 0) + math.hypot(max(qx, 0), max(qy, 0)) - radius


def segment_distance(x: float, y: float, ax: float, ay: float,
                     bx: float, by: float) -> float:
    vx, vy = bx - ax, by - ay
    length = vx * vx + vy * vy
    t = max(0.0, min(1.0, ((x - ax) * vx + (y - ay) * vy) / length))
    return math.hypot(x - (ax + t * vx), y - (ay + t * vy))


def inside_polygon(x: float, y: float, points: list[tuple[float, float]]) -> bool:
    inside = False
    j = len(points) - 1
    for i, (xi, yi) in enumerate(points):
        xj, yj = points[j]
        if ((yi > y) != (yj > y)) and x < (xj - xi) * (y - yi) / (yj - yi) + xi:
            inside = not inside
        j = i
    return inside


def render() -> bytes:
    pixels: list[tuple[int, int, int, int]] = []
    cursor = [(166, 124), (211, 148), (192, 157), (202, 181),
              (190, 186), (180, 163), (165, 175)]
    for py in range(N):
        for px in range(N):
            x, y = (px + 0.5) / SCALE, (py + 0.5) / SCALE
            bg_distance = rounded_rect(x, y, 17, 17, 239, 239, 52)
            if bg_distance > 0:
                color = (0, 0, 0, 0)
            else:
                mix = max(0.0, min(1.0, (x * .52 + y * .48) / 256))
                color = (round(24 - 10 * mix), round(139 - 65 * mix),
                         round(226 - 40 * mix), 255)
                pad = rounded_rect(x, y, 48, 59, 207, 197, 30)
                if abs(pad) <= 6.4:
                    color = (255, 255, 255, 255)
                elif pad < -6.4:
                    color = (max(0, color[0] - 1), min(255, color[1] + 15),
                             min(255, color[2] + 24), 255)
                if abs(x - 128) <= 3.0 and 76 <= y <= 179:
                    color = (238, 248, 255, 255)
                # Small touch markers on each side of the separator.
                if (math.hypot(x - 88, y - 128) <= 6.0
                        or math.hypot(x - 145, y - 128) <= 6.0):
                    color = (255, 255, 255, 255)
                if inside_polygon(x, y, cursor):
                    edge = min(segment_distance(x, y, *cursor[i], *cursor[(i + 1) % len(cursor)])
                               for i in range(len(cursor)))
                    color = (7, 49, 96, 255) if edge < 2.5 else (255, 255, 255, 255)
            pixels.append(color)
    # Box-filter the supersampled image for smooth edges.
    out: list[tuple[int, int, int, int]] = []
    for y in range(SIZE):
        for x in range(SIZE):
            samples = [pixels[(y * 2 + dy) * N + x * 2 + dx] for dy in range(2) for dx in range(2)]
            out.append(tuple(sum(sample[channel] for sample in samples) // 4 for channel in range(4)))

    rows = []
    for y in range(SIZE):
        row = bytearray([0])
        for r, g, b, a in out[y * SIZE:(y + 1) * SIZE]:
            row.extend((r, g, b, a))
        rows.append(bytes(row))

    def chunk(kind: bytes, data: bytes) -> bytes:
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data) & 0xffffffff)

    png = (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", SIZE, SIZE, 8, 6, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(b"".join(rows), 9)) + chunk(b"IEND", b""))
    header = struct.pack("<HHH", 0, 1, 1)
    entry = struct.pack("<BBBBHHII", 0, 0, 0, 0, 1, 32, len(png), len(header) + 16)
    return header + entry + png


if __name__ == "__main__":
    destination = ROOT / "assets" / "peripherals.ico"
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_bytes(render())
    print(destination)
