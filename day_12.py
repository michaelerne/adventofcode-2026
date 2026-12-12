"""Day 12. Find the shortest path across the recursively expanded workshop.

In these schematics, only the midpoint opening on each side of a room can
lead through to another opening. The other openings along an expanded edge
lead to dead ends. A room of any depth can therefore be summarized by at
most six crossing costs, one for each reachable pair of doors.

Start at the bottom. On a mundane floor, BFS finds the cost between reachable
doors. In a recursive layout, each tile is a child room whose crossing costs
we already know. Dijkstra tracks which tile we are in and which side we
entered. Leaving a child through its east door, for example, enters its
neighbor through the west door. Each pass gives us the costs one level up.

Crossing costs count floor cells, including both endpoints. The door cells
on either side of a boundary are adjacent, so the cell counts add directly.
The final west-to-east crossing of T takes one fewer step than it has cells.
"""

import re
from collections import deque
from heapq import heappop, heappush
from itertools import batched

from run_util import run_puzzle

NORTH, EAST, SOUTH, WEST = range(4)
OPPOSITE = (SOUTH, WEST, NORTH, EAST)


class Grid:
    def __init__(self, block):
        rows = block.splitlines()
        size = len(rows)
        stride = size + 2
        border = " " * stride
        self.cells = border + "".join(f" {row} " for row in rows) + border
        self.steps = (-stride, 1, stride, -1)
        mid, last = size // 2, size - 1
        doors = ((0, mid), (mid, last), (last, mid), (mid, 0))
        self.doors = [(row + 1) * stride + col + 1 for row, col in doors]
        # Landing in the padding outside a door completes the last child crossing.
        self.exits = {cell + step: side for side, (cell, step) in enumerate(zip(self.doors, self.steps))}
        self.fixed_routes = {}

    def floor_lengths(self):
        # Crossings are reversible. Searching from the first three doors covers all six pairs.
        for side, door in enumerate(self.doors[:-1]):
            distances = {door: 1}
            queue = deque([door])
            while queue:
                cell = queue.popleft()
                for step in self.steps:
                    neighbor = cell + step
                    if self.cells[neighbor] == "." and neighbor not in distances:
                        distances[neighbor] = distances[cell] + 1
                        queue.append(neighbor)
            for other in range(side + 1, 4):
                if self.doors[other] in distances:
                    yield side, other, distances[self.doors[other]]

    def routes(self, turns, door_pairs):
        if door_pairs in self.fixed_routes:
            return self.fixed_routes[door_pairs]
        moves = [turns[tile] for tile in self.cells]
        paths = {}
        unique = True
        for side, door in enumerate(self.doors[:-1]):
            queue = [(0, (door, side), ())]
            seen = set()
            while queue:
                length, state, path = heappop(queue)
                if state in seen:
                    # Two paths reach this state. Their relative costs can change at the next depth.
                    unique = False
                    continue
                seen.add(state)
                cell, entry = state
                if cell in self.exits and side < self.exits[cell]:
                    paths[side, self.exits[cell]] = path
                for exit_side, arrival, key, cost in moves[cell][entry]:
                    neighbor = cell + self.steps[exit_side]
                    if moves[neighbor][arrival] or neighbor in self.exits:
                        heappush(queue, (length + cost, (neighbor, arrival), path + (key,)))
        # With the same reachable door pairs, a unique path only needs its costs summed again.
        if unique:
            self.fixed_routes[door_pairs] = paths
        return paths


def part_a(data: str, expansions: int = 8) -> int:
    layouts, lengths = {}, {}
    for header, layout, floor in batched(re.split(r"\n\s*\n", data.strip()), 3):
        name = header.split('"')[1]
        layouts[name] = Grid(layout)
        for entry, exit_side, cost in Grid(floor).floor_lengths():
            lengths[name, entry, exit_side] = cost

    # Even at zero expansions, T is a layout of mundane rooms that we must cross.
    for _ in range(max(0, expansions) + 1):
        turns = {tile: [[], [], [], []] for tile in (*layouts, " ")}
        for key, cost in lengths.items():
            name, entry, exit_side = key
            turns[name][entry].append((exit_side, OPPOSITE[exit_side], key, cost))
            turns[name][exit_side].append((entry, OPPOSITE[entry], key, cost))
        door_pairs = frozenset(lengths)
        lengths = {
            (name, *pair): sum(lengths[key] for key in path)
            for name, layout in layouts.items()
            for pair, path in layout.routes(turns, door_pairs).items()
        }
    return lengths["T", EAST, WEST] - 1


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
