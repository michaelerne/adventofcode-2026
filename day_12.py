import re
from heapq import heappop, heappush
from math import inf

from run_util import run_puzzle

NORTH, EAST, SOUTH, WEST = range(4)
DIRECTIONS = ((-1, 0), (0, 1), (1, 0), (0, -1))
OPPOSITE = (SOUTH, WEST, NORTH, EAST)


def parse_data(data: str):
    blocks = iter(re.split(r"\n\s*\n", data.strip()))
    layouts, floors = {}, {}
    for header in blocks:
        name = header.split('"')[1]
        layouts[name] = next(blocks).splitlines()
        floors[name] = next(blocks).splitlines()
    return layouts, floors


def midpoint_doors(size):
    mid = size // 2
    return ((0, mid), (mid, size - 1), (size - 1, mid), (mid, 0))


def door_distances(doors, neighbors):
    crossings = []

    for entry_door in doors:
        distances = {entry_door: 0}
        queue = [(0, entry_door)]

        while queue:
            steps, node = heappop(queue)

            if steps != distances[node]:
                continue

            for neighbor, cost in neighbors(node):
                next_steps = steps + cost

                if next_steps < distances.get(neighbor, inf):
                    distances[neighbor] = next_steps
                    heappush(queue, (next_steps, neighbor))

        reachable_exits = {
            side: distances[exit_door]
            for side, exit_door in enumerate(doors)
            if exit_door != entry_door and exit_door in distances
        }
        crossings.append(reachable_exits)
    return crossings


def mundane_distances(floor):
    size = len(floor)

    def neighbors(cell):
        row, col = cell

        for row_step, col_step in DIRECTIONS:
            next_row, next_col = row + row_step, col + col_step

            if (
                    0 <= next_row < size
                    and 0 <= next_col < size
                    and floor[next_row][next_col] == "."
            ):
                yield (next_row, next_col), 1

    return door_distances(midpoint_doors(size), neighbors)


def recursive_distances(layout, child_distances):
    size = len(layout)

    def neighbors(door):
        row, col, side = door
        room_type = layout[row][col]

        for exit_side, steps in child_distances[room_type][side].items():
            yield (row, col, exit_side), steps

        row_step, col_step = DIRECTIONS[side]
        next_row, next_col = row + row_step, col + col_step

        if 0 <= next_row < size and 0 <= next_col < size:
            yield (next_row, next_col, OPPOSITE[side]), 1

    doors = [(row, col, side) for side, (row, col) in enumerate(midpoint_doors(size))]
    return door_distances(doors, neighbors)


def part_a(data: str, expansions: int = 8) -> int:
    layouts, floors = parse_data(data)
    room_distances = {name: mundane_distances(floor) for name, floor in floors.items()}

    for _ in range(expansions):
        room_distances = {
            name: recursive_distances(layout, room_distances)
            for name, layout in layouts.items()
        }

    solution = recursive_distances(layouts["T"], room_distances)[WEST][EAST]
    return solution


EXAMPLE = """Room "T":

92tt9
2929t
TTt2T
ttt29
99t9t

##.##
##..#
..#..
#...#
##.##


Room "t":

t9tt9
9t2tt
t9t9t
tt22t
9tt29

##.##
##..#
..#..
#..##
##.##


Room "9":

92229
ttt9t
t2ttt
t9t29
9tt9t

##.##
###.#
..#..
#.###
##.##


Room "2":

92299
222t2
222t2
9t222
29229

##.##
#..##
..#..
##..#
##.##"""


def main():
    examples = [
        (EXAMPLE, 19_472_200, None)
    ]
    day = int(__file__.split('/')[-1].split('.')[0][-2:])
    run_puzzle(day, part_a, None, examples)


if __name__ == '__main__':
    main()
