from math import isqrt

from run_util import run_puzzle


def parse_data(data: str) -> tuple[str, int, int]:
    seed, start, length = (line.split(": ", 1)[1] for line in data.strip().splitlines())
    return seed, int(start), int(length)


def letter_at(seed: str, position: int) -> str:
    while position > len(seed):
        appended_before = position - len(seed) - 1
        step = (isqrt(8 * appended_before + 1) + 1) // 2
        block_end = len(seed) + step * (step + 1) // 2
        position = step + (block_end - position)
    return seed[position - 1]


def password(data: str, offset: int) -> str:
    seed, start, length = parse_data(data)
    start += offset
    return "".join(letter_at(seed, position) for position in range(start, start + length))


def part_a(data: str) -> str:
    return password(data, 0)


def part_b(data: str) -> str:
    return password(data, 100_000_000_000_000)


def main() -> None:
    examples = [
        ("""Seed: abcde
Password start: 60
Password length: 8""", "dceacbed", "edebcaac"),
    ]
    day = int(__file__.split('/')[-1].split('.')[0][-2:])
    run_puzzle(day, part_a, part_b, examples)


if __name__ == '__main__':
    main()
