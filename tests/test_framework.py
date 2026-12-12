import unittest
from dataclasses import replace

import numpy as np

from shared.geometry import grid
from shared.suspension import Corner, RIDGE, SHAKEDOWN
from tools.glb import inspect


class GeometryTests(unittest.TestCase):
    def test_seam_and_winding(self):
        rows = [[0, 1, 2], [3, 4, 5]]
        vertices, faces = grid(rows, True)
        self.assertEqual(vertices, list(range(6)))
        self.assertEqual(faces, [(0,1,4,3), (1,2,5,4), (2,0,3,5)])
        self.assertEqual(grid(rows)[1], faces[:-1])

    def test_ragged_rows(self):
        with self.assertRaises(ValueError):
            grid([[0, 1], [2]])


class SuspensionTests(unittest.TestCase):
    def test_equilibrium(self):
        for tune in (RIDGE, SHAKEDOWN):
            corner = Corner(tune, True)
            self.assertEqual(corner.step(1/480, 0, 0, 0, 6900), (0, 0, 6900))

    def test_airborne_and_bump_limits(self):
        corner = Corner(RIDGE, False, height=.4)
        result = corner.step(1/480, -1, 0, 0, 6900)
        self.assertEqual(result.load, 0)
        self.assertEqual(result.travel, RIDGE.rear_limit)
        self.assertGreater(result.force, RIDGE.rear_rate * .4)
        self.assertLess(corner.velocity, 0)

    def test_settles(self):
        for tune, rate in [(RIDGE, 480), (SHAKEDOWN, 240)]:
            corner = Corner(tune, True, height=.05)
            for _ in range(rate):
                corner.step(1/rate, 0, 0, 0, 6900)
            self.assertAlmostEqual(corner.height, 0, places=6)

    def test_bad_inputs(self):
        with self.assertRaises(ValueError):
            replace(RIDGE, wheel_mass=0)
        with self.assertRaises(ValueError):
            Corner(RIDGE, True).step(0, 0, 0, 0, 6900)


class ExportTests(unittest.TestCase):
    def setUp(self):
        self.data = bytearray()
        views, accessors = [], []
        for kind, values in [('VEC3', [[0,0,0],[1,0,0],[0,1,0]]),
                             ('SCALAR', [0,1,2]), ('SCALAR', [0,1]),
                             ('VEC4', [[0,0,0,1],[1,0,0,0]])]:
            index = len(views)
            buf = np.array(values, dtype='<u4' if index == 1 else '<f4')
            views.append(dict(buffer=0, byteOffset=len(self.data), byteLength=buf.nbytes))
            accessors.append(dict(bufferView=index, componentType=5125 if index == 1 else 5126,
                                  type=kind, count=len(values)))
            self.data.extend(buf.tobytes())
        primitive = dict(attributes={'POSITION':0}, indices=1)
        clip = dict(channels=[dict(target=dict(node=0, path='rotation'), sampler=0)],
                    samplers=[dict(input=2, output=3)])
        self.doc = dict(buffers=[dict(byteLength=len(self.data))], bufferViews=views,
                        accessors=accessors, meshes=[dict(primitives=[primitive])],
                        nodes=[dict(mesh=0)], animations=[clip])

    def test_valid(self):
        self.assertEqual(inspect(self.doc, self.data, 'sample.glb'), 1)

    def test_corrupt_buffers(self):
        for index, value, error in [(0, np.nan, 'Non-finite'), (1, 3, 'triangle'),
                                    (2, 1, 'times'), (3, 2, 'quaternion')]:
            with self.subTest(index=index):
                data = self.data.copy()
                offset = self.doc['bufferViews'][index]['byteOffset']
                np.frombuffer(data, '<u4' if index == 1 else '<f4', 1, offset)[0] = value
                with self.assertRaisesRegex(ValueError, error):
                    inspect(self.doc, data, 'sample.glb')
