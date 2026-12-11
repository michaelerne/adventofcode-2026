from bisect import bisect_left, bisect_right
from itertools import accumulate
from operator import gt, lt

TARGET_ITEM = 2026


def parse_data(data: str):
    for line in data.splitlines():
        tokens = line.split()
        sign, offset = (1, tokens[4]) if tokens[3] == "+" else (-1, tokens[2])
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


def right_hand_rules(data: str):
    orientation, origin = 1, 0
    rules = []
    for sign, offset, condition in parse_data(data):
        next_origin = sign * origin + offset
        if condition:
            compare, limit = condition
            moves_right = (compare is gt) == (orientation > 0)
            cut = orientation * (limit - origin) + moves_right
            shift = orientation * (next_origin - origin)
            if not moves_right:
                shift *= -sign
            rules.append((cut, sign, shift + (sign < 0)))
            if moves_right:
                continue
        orientation *= sign
        origin = next_origin
    return rules, orientation * (TARGET_ITEM - origin)


def preimage_edges(edges, cut, sign, offset):
    left = bisect_left(edges, cut)
    if sign > 0:
        right = bisect_right(edges, cut + offset)
        tail = [x - offset for x in edges[right:]]
    else:
        right = bisect_left(edges, offset - cut)
        tail = [offset - x for x in reversed(edges[:right])]
    seam = [cut] if left % 2 != right % 2 else []
    return edges[:left] + seam + tail


def part_b(data: str) -> int:
    rules, target = right_hand_rules(data)
    edges = [target, target + 1]
    while len(edges) <= len(rules):
        edges = preimage_edges(edges, *rules.pop())
        if not edges:
            return 0

    lengths = (hi - lo for lo, hi in zip(edges[::2], edges[1::2]))
    prefix_counts = list(accumulate(lengths, initial=0))
    layers = []

    def count_below(x):
        count, direction = 0, 1
        for cut, sign, offset, adjustment in reversed(layers):
            if x >= cut:
                count += direction * adjustment
                direction *= sign
                x = sign * x + offset
        index = bisect_right(edges, x)
        rank = prefix_counts[index // 2]
        if index % 2:
            rank += x - edges[index - 1]
        return count + direction * rank

    total = prefix_counts[-1]
    for cut, sign, offset in reversed(rules):
        adjustment = count_below(cut) - sign * count_below(sign * cut + offset)
        total = adjustment + (total if sign > 0 else 0)
        if total == 0:
            return 0
        layers.append((cut, sign, offset, adjustment))
    return total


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
