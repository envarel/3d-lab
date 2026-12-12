"""Ordered vertex and face buffers. Coordinates are in the caller's local units."""
from math import cos, sin, tau


def quads(rows, width, loop=False):
    if rows < 2 or width < (3 if loop else 2):
        raise ValueError('Insufficient grid dimensions')
    for row in range(rows - 1):
        for col in range(width if loop else width - 1):
            a = row * width + col
            b = row * width + (col + 1) % width
            yield a, b, b + width, a + width


def grid(rows, loop=False):
    if not rows or any(len(r) != len(rows[0]) for r in rows):
        raise ValueError('Expected rectangular rows')
    return [v for row in rows for v in row], list(quads(len(rows), len(rows[0]), loop))


def box(center, x, y, z):
    """Half-axis vectors control orientation and size."""
    vertices = [center + i*x + j*y + k*z for k in (-1, 1)
                for i, j in ((-1,-1), (1,-1), (1,1), (-1,1))]
    return vertices, [(3,2,1,0), (4,5,6,7), *quads(2, 4, True)]


def rod(a, b, x, y, radius, segments, end_radius=None):
    """Caller supplies a transverse orthonormal basis. Caps use separate normals."""
    if end_radius is None:
        end_radius = radius
    dirs = [cos(i*tau/segments)*x + sin(i*tau/segments)*y for i in range(segments)]
    vertices = [a + t*radius for t in dirs] + [b + t*end_radius for t in dirs]
    return vertices, list(quads(2, segments, True)), [range(segments-1,-1,-1), range(segments,2*segments)]
