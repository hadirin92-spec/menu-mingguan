"""Generate app icons using only Python stdlib."""
import struct
import zlib
import math

def write_png(filename, w, h, pixel_fn):
    sig = b'\x89PNG\r\n\x1a\n'
    def chunk(type_, data):
        crc = zlib.crc32(type_ + data) & 0xffffffff
        return struct.pack('>I', len(data)) + type_ + data + struct.pack('>I', crc)
    ihdr = chunk(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 6, 0, 0, 0))
    raw = bytearray()
    for y in range(h):
        raw.append(0)
        for x in range(w):
            r, g, b, a = pixel_fn(x, y)
            raw.extend((r, g, b, a))
    idat = chunk(b'IDAT', zlib.compress(bytes(raw), 6))
    iend = chunk(b'IEND', b'')
    with open(filename, 'wb') as f:
        f.write(sig + ihdr + idat + iend)
    print(f"  -> {filename} ({w}x{h})")

def make_icon(size, filename, maskable=False):
    # iOS-style rounded square with gradient + simple plate icon
    radius = size * (0.0 if maskable else 0.22)
    pad = size * 0.1 if maskable else 0  # safe zone for maskable
    inner = size - 2 * pad

    def pixel(x, y):
        # Rounded corners
        if radius > 0:
            cx = min(x, size - 1 - x)
            cy = min(y, size - 1 - y)
            if cx < radius and cy < radius:
                dx = radius - cx
                dy = radius - cy
                if dx*dx + dy*dy > radius*radius:
                    return (0, 0, 0, 0)

        # Gradient background (orange -> teal)
        t = ((x + y) / (2 * size)) ** 0.9
        r = int(255 * (1 - t) + 46 * t)
        g = int(107 * (1 - t) + 196 * t)
        b = int(53 * (1 - t) + 182 * t)

        # Center plate (white circle with dark rim)
        cx = size / 2
        cy = size / 2
        plate_outer = inner * 0.36
        plate_inner = inner * 0.28
        dist = math.sqrt((x - cx) ** 2 + (y - cy) ** 2)

        if dist < plate_outer:
            if dist > plate_inner:
                # Rim - slightly darker
                return (255, 255, 255, 230)
            # Inner plate
            return (255, 246, 235, 255)

        # Background
        return (r, g, b, 255)

    write_png(filename, size, size, pixel)

print("Generating icons...")
make_icon(180, 'icon-180.png')
make_icon(192, 'icon-192.png')
make_icon(512, 'icon-512.png')
make_icon(512, 'icon-maskable-512.png', maskable=True)
print("Done.")
