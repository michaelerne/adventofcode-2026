from collections import deque

from run_util import run_puzzle


def parse_button(token):
    label = token[1:-1]
    if label == "oct":
        return lambda value: int(format(value, "o"))
    if label == "bksp":
        return lambda value: value // 10
    if "->" in label:
        old, new = label.split("->")
        return lambda value: int(str(value).replace(old, new))
    if label.startswith("*"):
        factor = int(label[1:])
        return lambda value: value * factor
    if label.startswith("/"):
        divisor = int(label[1:])
        return lambda value: value // divisor

    suffix = int(label)
    scale = 10 ** len(label)
    return lambda value: value * scale + suffix


def part_a(data):
    buttons = [parse_button(token) for token in data.split()]
    seen = {0}
    frontier = {0}

    for _ in range(3):
        reachable = {button(value) for value in frontier for button in buttons}
        frontier = reachable - seen
        seen.update(frontier)

    return sum(seen)


def part_b(data):
    buttons = [parse_button(token) for token in data.split()]
    seen = {0}
    queue = deque([0])

    while queue:
        value = queue.popleft()
        for button in buttons:
            candidate = button(value)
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
