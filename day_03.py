from run_util import run_puzzle


TREE_BITS = str.maketrans(".#", "01")


def pack_tree_grid(data):
    rows = data.splitlines()
    width = max(map(len, rows), default=0)
    max_side = max(0, min(width, len(rows)) - 1)

    stride = width + max_side
    padded = "".join(row.ljust(stride, ".") for row in rows)
    trees = int(padded.translate(TREE_BITS) or "0", 2)
    return trees, stride, max_side


def part_a(data):
    trees, stride, max_side = pack_tree_grid(data)
    squares = 0
    for side in range(1, max_side + 1):
        vertical_pairs = trees & (trees >> (side * stride))
        squares += (vertical_pairs & (vertical_pairs >> side)).bit_count()

    return squares


def part_b(data):
    trees, stride, max_span = pack_tree_grid(data)
    squares = 0
    for dx in range(1, max_span + 1):
        for dy in range(max_span - dx + 1):
            edges = trees & (trees >> (dy * stride + dx))
            squares += (edges & (edges >> (dx * stride - dy))).bit_count()
    return squares


def main():
    examples = [
        ("""#...#
.....
.....
.....
#...#""", 1, 1),
        (""".#..#
.....
.....
.#..#
.....""", 1, None),
        (""".....
.....
.##..
.##..
.....""", 1, None),
        ("""#.###
.##.#
##.##
.#.#.
.##.#""", 1, 5),
        ("""#..#
.##.
.##.
#..#""", 2, None),
        ("""#...#
.....
..#.#
.....
#.#.#""", 2, None),
        ("""#...#..
.......
..#...#
.......
#...#..
.......
..#...#""", 2, None),
        (""".##..
.##.#
.....
#.##.
..##.""", 2, None),
        ("""#.#.#
.....
#.#.#
.....
#.#.#""", 5, None),
        ("""#####
#####
#####
#####
#####""", 30, None),
        (""".#...
....#
.....
#....
...#.""", None, 1),
        ("""..#..
.....
#...#
.....
..#..""", None, 1),
        ("""....#..
.......
#......
.......
......#
.......
..#....""", None, 1),
        ("""#..#..#
.......
.......
#..#..#
.......
.......
#..#..#""", None, 6),
        ("""..#....
....#..
.#....#
...#...
#....#.
..#....
....#..""", None, 6),
        ("""#######
#######
#######
#######
#######
#######
#######""", None, 196),
    ]
    day = int(__file__.split('/')[-1].split('.')[0][-2:])
    run_puzzle(day, part_a, part_b, examples)


if __name__ == '__main__':
    main()
