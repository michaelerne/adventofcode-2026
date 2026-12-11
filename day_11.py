from bisect import bisect_right
from math import inf
from operator import gt, lt


TARGET_ITEM = 2026
BLOCK_THRESHOLD = 8


def parse_data(data: str):
    for line in data.splitlines():
        tokens = line.split()
        if tokens[3] == "+":
            sign, offset = 1, tokens[4]
        else:
            sign, offset = -1, tokens[2]
        condition = None
        if len(tokens) > 5:
            compare = lt if tokens[-2] == "<" else gt
            condition = compare, int(tokens[-1])
        yield sign, int(offset), condition


def part_a(data: str) -> int:
    acc = TARGET_ITEM
    for sign, offset, condition in parse_data(data):
        if condition is not None:
            compare, limit = condition
            if not compare(acc, limit):
                continue
        acc = sign * acc + offset
    return acc


def affine_blocks(data: str):
    identity = (-inf, inf, 1, 0)
    pieces = [identity]
    for sign, offset, condition in parse_data(data):
        if condition is None:
            pieces = [
                (lo, hi, sign * slope, sign * bias + offset)
                for lo, hi, slope, bias in pieces
            ]
            continue

        compare, limit = condition
        following = []
        for lo, hi, slope, bias in pieces:
            crossing = slope * (limit - bias)
            moved = sign * slope, sign * bias + offset
            kept = slope, bias
            if (compare is lt) == (slope > 0):
                cut = crossing
                left, right = moved, kept
            else:
                cut = crossing + 1
                left, right = kept, moved
            if lo < cut:
                following.append((lo, min(hi, cut), *left))
            if cut < hi:
                following.append((max(lo, cut), hi, *right))
        pieces = following
        if len(pieces) >= BLOCK_THRESHOLD:
            yield pieces
            pieces = [identity]
    if pieces != [identity]:
        yield pieces


def count_below(x, tables):
    count, direction = 0, 1
    for cuts, segments in reversed(tables):
        sign, offset, base = segments[bisect_right(cuts, x)]
        count += direction * base
        if sign == 0:
            return count
        x = sign * x + offset
        direction *= sign
    return count + direction * (x > TARGET_ITEM)


def part_b(data: str) -> int:
    tables = []
    suffix_count = 1
    for pieces in reversed(list(affine_blocks(data))):
        ranks = {-inf: 0, inf: suffix_count}
        cuts, segments = [], []
        block_count = 0
        for lo, hi, sign, bias in pieces:
            boundary_offset = bias + (sign < 0)
            start = -sign * inf if lo == -inf else sign * lo + boundary_offset
            stop = sign * inf if hi == inf else sign * hi + boundary_offset
            for boundary in (start, stop):
                if boundary not in ranks:
                    ranks[boundary] = count_below(boundary, tables)

            cuts.append(lo)
            start_rank, stop_rank = ranks[start], ranks[stop]
            if start_rank == stop_rank:
                segments.append((0, 0, block_count))
            else:
                segments.append((sign, boundary_offset, block_count - sign * start_rank))
                block_count += sign * (stop_rank - start_rank)

        if block_count == 0:
            return 0
        tables.append((cuts[1:], segments))
        suffix_count = block_count
    return suffix_count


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
