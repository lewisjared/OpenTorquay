import unittest
from scope import pulses


class TestScope(unittest.TestCase):
    def test_edges_and_noise(self):
        rows = [(0, 0), (10, 3.3), (40, 1.6), (41, 1.7), (310, 0),
                (1210, 3.3), (2110, 0), (2120, 0)]
        self.assertEqual(list(pulses(rows, 1.65, 0.1)), [300, -900, 900])

    def test_inverted(self):
        self.assertEqual(list(pulses(enumerate([5, 0, 5, 5, 0]), 2.5, .1)), [-1, 2])

    def test_reset(self):
        with self.assertRaises(ValueError):
            list(pulses([(1, 0), (0, 5)], 2.5, .1))


class TestCSV(unittest.TestCase):
    def load(self, header, data):
        from pathlib import Path
        from tempfile import TemporaryDirectory
        from scope import samples
        with TemporaryDirectory() as folder:
            path = Path(folder) / "test.csv"
            path.write_text(header + data)
            return list(pulses(samples(path, 1, 2, 1e6), 1.65, 0.1))

    def test_rigol_index(self):
        self.assertEqual(self.load("X,CH1,Start,Increment,\ns,V,-1e-3,2e-6,\n",
                                   "0,0,\n1,3,\n2,3,\n3,0,\n"), [4])

    def test_seconds(self):
        self.assertEqual(self.load("Time,CH1\ns,V\n",
                                   "0,0\n0.0001,3\n0.0004,0\n"), [300])

    def test_missing_increment(self):
        with self.assertRaises(ValueError):
            self.load("X,CH1,Start,Increment\ns,V,0,\n", "0,0\n")
