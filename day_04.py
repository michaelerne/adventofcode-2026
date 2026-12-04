from run_util import run_puzzle


def shortest_period(barcode):
    known = [(i, color) for i, color in enumerate(barcode) if color != "?"]
    for period in range(1, len(barcode)):
        slots = [None] * period
        for i, color in known:
            slot = i % period
            if slots[slot] is not None and slots[slot] != color:
                break
            slots[slot] = color
        else:
            return period
    return len(barcode)


def part_a(data):
    return sum(shortest_period(barcode) for barcode in data.splitlines())


def part_b(data):
    return shortest_period(data.replace("\n", ""))


def main():
    examples = [
        ("""rgbrgbrgbr
?rv
o??v???y
??bg?v??
??b?????
???""", 16, None),
        ("rgbrgbrgbr", 3, None),
        ("?rv", 2, None),
        ("o??v???y", 5, None),
        ("??bg?v??", 4, None),
        ("??b?????", 1, None),
        ("???", 1, None),
        ("""rro??
?g
?g???
??r?????
??g?
??
yy?v?o
???v
b?g??
?y??v?or
????r?o
??
?????
?r??v?r""", None, 16),
    ]
    day = int(__file__.split('/')[-1].split('.')[0][-2:])
    run_puzzle(day, part_a, part_b, examples)


if __name__ == '__main__':
    main()
