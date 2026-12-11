from collections import Counter
from math import inf
from operator import gt, lt


def parse_data(data: str):
    for line in data.splitlines():
        _, _, left, op, right, *guard = line.split()
        sign, offset = (1, right) if op == "+" else (-1, left)
        condition = None
        if guard:
            _, _, comparison, limit = guard
            compare = lt if comparison == "<" else gt
            condition = compare, int(limit)
        yield sign, int(offset), condition


def part_a(data: str) -> int:
    acc = 2026
    for sign, offset, condition in parse_data(data):
        if condition is not None:
            compare, limit = condition
            if not compare(acc, limit):
                continue
        acc = sign * acc + offset
    return acc


def part_b(data: str) -> int:
    ranges = {(-inf, inf): 1}
    for sign, offset, condition in parse_data(data):
        following = Counter()
        for (lo, hi), count in ranges.items():
            if condition is not None:
                compare, limit = condition
                if compare is lt:
                    skip_lo, skip_hi = max(lo, limit), hi
                    hi = min(hi, limit - 1)
                else:
                    skip_lo, skip_hi = lo, min(hi, limit)
                    lo = max(lo, limit + 1)
                if skip_lo <= skip_hi:
                    following[skip_lo, skip_hi] += count

            if lo <= hi:
                if sign == -1:
                    lo, hi = -hi, -lo
                following[lo + offset, hi + offset] += count
        ranges = following

    return sum(count for (lo, hi), count in ranges.items() if lo <= 2026 <= hi)


def main():
    from run_util import run_puzzle

    examples = [
        ("""acc = acc + 48 if acc < 460
acc = 1538 - acc
acc = 2109 - acc if acc > 1055
acc = acc + 513
acc = acc + -8 if acc > 1554
acc = 3937 - acc
acc = 4773 - acc if acc > 2385
acc = acc + 1 if acc > 2380
acc = 4765 - acc if acc < 2382
acc = acc + -1 if acc < 2384
acc = 4769 - acc if acc < 2385
acc = acc + -359""", 3545, 40)
    ]
    day = int(__file__.split('/')[-1].split('.')[0][-2:])
    run_puzzle(day, part_a, part_b, examples)


if __name__ == '__main__':
    main()
