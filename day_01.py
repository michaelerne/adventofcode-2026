from math import prod

from run_util import run_puzzle
from collections import Counter

def parse_data(data):
    return map(int, data.strip().split("\n"))


def part_a(data):
    data = parse_data(data)
    counter = Counter(data)
    answer = prod(x for x, _ in counter.most_common(3))
    return answer


def part_b(data):
    data = parse_data(data)
    counter = Counter(data)
    answer = prod(x for x, _ in counter.most_common()[-3:])
    return answer


def main():
    examples = [
        ("""57
57
55
57
76
78
57
45
43
78
43
76
43
78
57
45
57
76
43
43
76
""", 186276, 193050)
    ]
    day = int(__file__.split('/')[-1].split('.')[0][-2:])
    run_puzzle(day, part_a, part_b, examples)


if __name__ == '__main__':
    main()