from collections import Counter

from run_util import run_puzzle

COLORS = "roygbv"


def period_divisor_masks(length):
    # distance 4 rules out periods 1, 2, 4 -> masks[4] = 0b1011
    masks = [0] * length
    for period in range(1, length):
        bit = 1 << (period - 1)
        for distance in range(period, length, period):
            masks[distance] |= bit
    return masks


def shortest_period(barcode, divisor_masks):
    excluded = 0
    known = []
    for i, color in enumerate(barcode):
        if color == "?":
            continue
        for j, other_color in known:
            if color != other_color:
                excluded |= divisor_masks[i - j]
        known.append((i, color))

    # r???g -> excluded 0b1011 -> first allowed 0b0100 -> period 3
    first_allowed = (excluded + 1) & ~excluded
    return first_allowed.bit_length()


def part_a(data):
    # "?rg" and "rg??" -> {"rg": 2}
    counts = Counter(line.strip("?") for line in data.splitlines())
    divisor_masks = period_divisor_masks(max(map(len, counts)))
    return sum(
        count * shortest_period(barcode, divisor_masks)
        for barcode, count in counts.items()
    )


def color_mask_pairs(barcode):
    zeroes = dict.fromkeys(COLORS + "?", "0")
    masks = []
    for color in COLORS:
        digits = str.maketrans(zeroes | {color: "1"})
        masks.append(int(barcode.translate(digits), 2))

    # r???g -> red 0b10000, green 0b00001, known 0b10001
    known = sum(masks)
    return [(mask, known ^ mask) for mask in masks]


def period_fits(mask_pairs, length, period):
    # r???g with period 2 -> r and g both land in slot 0
    for distance in range(period, length, period):
        for color, other_colors in mask_pairs:
            if color & (other_colors >> distance):
                return False
    return True


def part_b(data):
    barcode = "".join(data.splitlines())
    length = len(barcode)
    mask_pairs = color_mask_pairs(barcode)
    for period in range(1, length):
        if period_fits(mask_pairs, length, period):
            return period
    return length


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
        ("r???g", 3, 3),
        ("?rg\nrg??", 4, 2),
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
