from collections import deque

from run_util import run_puzzle


def parse_buttons(data):
    """Build a generator function for the available buttons."""
    factors = []
    divisors = []
    suffixes = []
    replacements = []
    has_octal = False

    for token in data.split():
        label = token[1:-1]
        if label == "oct":
            has_octal = True
        elif label == "bksp":
            divisors.append(10)
        elif "->" in label:
            replacements.append(label.split("->"))
        elif label.startswith("*"):
            factors.append(int(label[1:]))
        elif label.startswith("/"):
            divisors.append(int(label[1:]))
        else:
            suffixes.append((10 ** len(label), int(label)))

    def press_buttons(value):
        for factor in factors:
            yield value * factor
        for divisor in divisors:
            yield value // divisor
        for scale, suffix in suffixes:
            yield value * scale + suffix
        if has_octal:
            yield int(format(value, "o"))
        if replacements:
            digits = str(value)
            for old, new in replacements:
                if old in digits:
                    yield int(digits.replace(old, new))

    return press_buttons


def part_a(data):
    press_buttons = parse_buttons(data)
    seen = {0}
    frontier = {0}

    for _ in range(3):
        reachable = {candidate for value in frontier for candidate in press_buttons(value)}
        frontier = reachable - seen
        seen.update(frontier)

    return sum(seen)


def part_b(data):
    press_buttons = parse_buttons(data)
    seen = {0}
    queue = deque([0])

    while queue:
        value = queue.popleft()
        for candidate in press_buttons(value):
            if candidate <= 9999 and candidate not in seen:
                seen.add(candidate)
                queue.append(candidate)

    return sum(seen)


def main():
    examples = [
        ("[9] [*9] [/2] [1->9] [oct] [bksp]", 4268, 35_332_647)
    ]
    day = int(__file__.split('/')[-1].split('.')[0][-2:])
    run_puzzle(day, part_a, part_b, examples)


if __name__ == '__main__':
    main()
