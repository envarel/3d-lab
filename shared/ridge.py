"""Ridge and Red Canyon road profile, in metres along the direction of travel."""
from math import sin


def step(a, b, x):
    t = max(0, min(1, (x - a) / (b - a)))
    return t * t * t * (10 - 15 * t + 6 * t * t)

def centre(x):
    return 1.52 * step(0, 29, x) - 2.8 * step(61, 94, x) + 2.7 * step(134, 174, x)

def ramp(x, w):
    if x < -w:
        return 0
    if x > w:
        return x
    return 0.25 / w * (x + w) ** 2

def crest(x, start, peak, end, h):
    return h * ((ramp(x - start, 6) - ramp(x - peak, 1.65)) / (peak - start) - (ramp(x - peak, 1.65) - ramp(x - end, 7)) / (end - peak))

def road(x, y):
    a = y - centre(x)
    z = 4.7 * step(1, 32, x) + crest(x, 32, 46, 70, 2.24) + 3.45 * step(65, 95, x) + crest(x, 95, 112, 144, 3.15) - 5.6 * step(150, 191, x)
    z += 0.013 * sin(1.6 * x + 0.88 * y) + 0.005 * sin(x * 3.4 - 0.8 * y)
    z *= 1 if x > 8 else step(1, 8, x)
    z += 0.13 * sin(0.89 * x + 1.38 * a) * step(5, 10, x) * (1 - step(20, 27, x))
    z += 0.075 * sin(1.02 * x - 1.4 * a) * step(66, 70, x) * (1 - step(82, 90, x))
    z += 0.083 * sin(0.91 * x + 0.83 * a) * step(140, 147, x) * (1 - step(163, 171, x))
    z += step(2.25, 6, abs(a)) * (0.65 + 0.33 * sin(x * 0.9 + y) + 0.52 * sin(x * 0.36 - 0.8 * y) + 0.36 * sin(y * 2.46 + 1.255 * x))
    return z
