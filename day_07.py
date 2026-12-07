from collections.abc import Iterator
from fractions import Fraction
from math import gcd

from run_util import run_puzzle

Coordinate = int | Fraction
References = tuple[str, ...]
Coefficients = dict[str, int]


def coordinates(text: str) -> tuple[int, int]:
    x, y = text.split(",")
    return int(x), int(y)


def clues(data: str) -> Iterator[tuple[str, References, str | None]]:
    for line in data.splitlines():
        match line.split():
            case [name, "is", "at", offset]:
                yield name, (), offset
            case [name, "is", offset, "from", origin]:
                yield name, (origin,), offset
            case [name, "is", "between", left, "and", right]:
                yield name, (left, right), None


def half(value: Coordinate) -> Coordinate:
    return value // 2 if value % 2 == 0 else Fraction(value, 2)


def part_a(data: str) -> str:
    rules: dict[str, tuple[References, str | None]] = {
        name: (refs, offset) for name, refs, offset in clues(data)
    }

    def position(name: str) -> tuple[Coordinate, Coordinate]:
        refs, offset = rules[name]
        if offset is not None:
            dx, dy = coordinates(offset)
            if not refs:
                return dx, dy
            x, y = position(refs[0])
            return x + dx, y + dy
        x, y = position(refs[0])
        other_x, other_y = position(refs[1])
        return half(x + other_x), half(y + other_y)

    x, y = position("SHOVEL")
    return f"{x},{y}"


def part_b(data: str) -> str:
    pivots: dict[str, tuple[int, Coefficients, int, int]] = {}
    for name, refs, offset in clues(data):
        x, y = coordinates(offset) if offset is not None else (0, 0)
        row: Coefficients = {name: len(refs) or 1}
        for ref in refs:
            row[ref] = row.get(ref, 0) - 1
            if not row[ref]:
                del row[ref]
        while row:
            pivot = min(row)
            if pivot == "X" and len(row) > 1:
                pivot = min(row.keys() - {"X"})
            coefficient = row.pop(pivot)
            if pivot not in pivots:
                pivots[pivot] = coefficient, row, x, y
                break
            divisor, known, known_x, known_y = pivots[pivot]
            common = gcd(coefficient, divisor)
            scale, factor = divisor // common, coefficient // common
            if scale != 1:
                row = {key: value * scale for key, value in row.items()}
            for key, value in known.items():
                row[key] = row.get(key, 0) - factor * value
                if not row[key]:
                    del row[key]
            x, y = x * scale - known_x * factor, y * scale - known_y * factor
    divisor, _, x, y = pivots["X"]
    return f"{Fraction(x, divisor)},{Fraction(y, divisor)}"


def main() -> None:
    examples = [
        ("""A is at 10606,13707
B is +17,-161 from A
C is -91,+60 from D
E is at 10379,13888
G is +0,-0 from H
SHOVEL is between F and C
F is at 9960,13817
D is between E and B""", "10185,13797", None),
        ("""A is at 10,6
A is between X and B
B is +4,-2 from X""", None, "8,7"),
    ]
    day = int(__file__.split('/')[-1].split('.')[0][-2:])
    run_puzzle(day, part_a, part_b, examples)


if __name__ == '__main__':
    main()
