import pathlib
import random
from fractions import Fraction

ROOT = pathlib.Path(__file__).resolve().parent


def scalar_expected(j9, i9):
    valid = abs(j9) <= 1000000000000 and abs(i9) <= 1000000000000
    if not valid:
        return 0, 0
    exact = Fraction(2, 9) * Fraction(j9) - Fraction(i9)
    scaled = exact * 9
    assert scaled.denominator == 1
    return int(scaled), 1


def vector_expected(values):
    valid = all(abs(value) <= 1000000000 for value in values)
    if not valid:
        return [0] * 10 + [0]
    total = sum(values)
    outputs = []
    for value in values:
        exact = Fraction(2, 9) * Fraction(total) - Fraction(value)
        scaled = exact * 9
        assert scaled.denominator == 1
        outputs.append(int(scaled))
    return [total] + outputs + [1]


def main():
    scalar_rows = []
    for j9 in range(-45, 46):
        for i9 in range(-45, 46):
            expected, valid = scalar_expected(j9, i9)
            scalar_rows.append((j9, i9, expected, valid))
    for j9, i9 in [(1000000000000, -1000000000000), (-1000000000000, 1000000000000), (1000000000001, 0), (0, -1000000000001), (9, 0), (0, 1), (0, 0), (-9, -2)]:
        expected, valid = scalar_expected(j9, i9)
        scalar_rows.append((j9, i9, expected, valid))
    vector_rows = []
    vector_rows.append([0] * 9)
    vector_rows.append([65536] * 9)
    vector_rows.append([-65536] * 9)
    for index in range(9):
        row = [0] * 9
        row[index] = 65536
        vector_rows.append(row)
        row = [0] * 9
        row[index] = -65536
        vector_rows.append(row)
    vector_rows.append([1000000000] + [0] * 8)
    vector_rows.append([-1000000000] + [0] * 8)
    vector_rows.append([1000000001] + [0] * 8)
    vector_rows.append([0] * 8 + [-1000000001])
    rng = random.Random(20261218)
    for _ in range(1024):
        vector_rows.append([rng.randint(-1000000, 1000000) for _ in range(9)])
    for _ in range(256):
        vector_rows.append([rng.randint(-1000000000, 1000000000) for _ in range(9)])
    scalar_path = ROOT / "vectors" / "q9_scalar_vectors.txt"
    vector_path = ROOT / "vectors" / "q9_vector_vectors.txt"
    scalar_path.parent.mkdir(parents=True, exist_ok=True)
    with scalar_path.open("w", encoding="utf-8") as handle:
        for row in scalar_rows:
            handle.write(" ".join(str(value) for value in row) + "\n")
    with vector_path.open("w", encoding="utf-8") as handle:
        for values in vector_rows:
            expected = vector_expected(values)
            handle.write(" ".join(str(value) for value in values + expected) + "\n")
    return len(scalar_rows), len(vector_rows)


if __name__ == "__main__":
    main()
