from run_util import run_puzzle

WAYPOINTS = "oygbvr"
POSITION_BY_COLOR = {color: position for position, color in enumerate(WAYPOINTS, start=1)}


def parse_data(data: str) -> str:
    return data.strip()


def part_a(data: str) -> int:
    previous = 0
    wraps = 0
    for color in parse_data(data):
        position = POSITION_BY_COLOR[color]
        if position <= previous:
            wraps += 1
        previous = position
    return wraps * 6 + previous


def part_b(data: str) -> int:
    program = parse_data(data)
    last_color = next(color for color in WAYPOINTS if color in program)
    return (len(program) - 1) * 6 + POSITION_BY_COLOR[last_color]


def main():
    examples = [
        ("obbvb", 16, None),
        ("roygbv", 11, None),
        ("vbgyor", 30, None),
        ("vvvvvv", 35, None),
        ("ov", 5, 7),
        ("rybryb", None, 32),
        ("vrvbvg", None, 33),
        ("groovyyoyo", None, 55),
        ("roygbvroygbvroygbv", None, 103),
    ]
    run_puzzle(2, part_a, part_b, examples)


if __name__ == '__main__':
    main()
