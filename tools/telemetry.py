"""Compare a generated Drive.csv to a reviewed baseline in its original units."""
import argparse
from pathlib import Path
import numpy as np


def compare(reference, actual):
    with reference.open() as a, actual.open() as b:
        if a.readline().strip() != b.readline().strip():
            raise ValueError('Telemetry columns changed')
        expected, observed = [np.loadtxt(f, delimiter=',', ndmin=2) for f in (a, b)]
    if not expected.size or not np.isfinite(observed).all():
        raise ValueError('Invalid telemetry')
    np.testing.assert_allclose(observed, expected, rtol=0, atol=1e-6, equal_nan=False)
    print(actual, len(observed), 'samples, maximum absolute delta', abs(observed-expected).max())


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('reference', type=Path)
    parser.add_argument('actual', type=Path)
    args = parser.parse_args()
    compare(args.reference, args.actual)
