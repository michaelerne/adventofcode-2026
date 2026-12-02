from run_util import run_puzzle

WAYPOINTS = "oygbvr"


def parse_data(data: str) -> list[int]:
    return [WAYPOINTS.index(color) + 1 for color in data.strip()]


def travel_distance(positions: list[int]) -> int:
    current = 0
    distance = 0
    for target in positions:
        distance += target - current
        if target <= current:
            distance += len(WAYPOINTS)
        current = target
    return distance


def part_a(data: str) -> int:
    return travel_distance(parse_data(data))


def part_b(data: str) -> int:
    return travel_distance(sorted(parse_data(data), reverse=True))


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
