from run_util import run_puzzle
from itertools import combinations


def parse_data(data):
    return {
        (x, y)
        for y, row in enumerate(data.splitlines())
        for x, cell in enumerate(row) if cell == "#"
    }


def part_a(data):
    trees = parse_data(data)
    squares = set()

    for x, y in trees:
        right_candidates = [
            r_x
            for r_x, r_y in trees
            if r_y == y and r_x > x
        ]

        for right_x in right_candidates:
            side = right_x - x
            bottom_y = y + side

            if (x, bottom_y) in trees and (right_x, bottom_y) in trees:
                squares.add(
                    (
                        (x, y), (right_x, y),
                        (x, bottom_y), (right_x, bottom_y)
                    )
                )

    return len(squares)


def part_b(data):
    trees = parse_data(data)
    squares = set()

    for a, b in combinations(trees, 2):
        a_x, a_y = a
        b_x, b_y = b
        d_x, d_y = b_x - a_x, b_y - a_y

        for offset_x, offset_y in ((-d_y, d_x), (d_y, -d_x)):
            c = (a_x + offset_x, a_y + offset_y)
            d = (b_x + offset_x, b_y + offset_y)

            if c in trees and d in trees:
                squares.add(frozenset((a, b, c, d)))

    return len(squares)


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
