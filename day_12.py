import re
from functools import cache
from heapq import heappop, heappush
from itertools import batched, combinations

from run_util import run_puzzle

NORTH, EAST, SOUTH, WEST = range(4)
OPPOSITE = (SOUTH, WEST, NORTH, EAST)
FLOOR_BITS = str.maketrans(".#", "10")
FINISH = ("T", frozenset((WEST, EAST)))


def doors(size, stride, origin=0):
    mid, last = size // 2, size - 1
    west = origin + mid * stride
    return origin + mid, west + last, origin + last * stride + mid, west


@cache
def floor_frontiers(size):
    stride = size + 1
    ports = [1 << pos for pos in doors(size, stride)]
    layers = [side * stride**2 for side in range(3)]
    targets = {ports[b] << layers[a]: frozenset((a, b)) for a, b in combinations(range(4), 2)}
    frontier = sum(port << shift for port, shift in zip(ports, layers))
    return frontier, sum(1 << shift for shift in layers), sum(targets), targets


def floor_lengths(name, floor):
    stride = len(floor) + 1
    frontier, copies, door_mask, targets = floor_frontiers(len(floor))
    walkable = int("0".join(floor).translate(FLOOR_BITS)[::-1], 2)
    remaining = walkable * copies & ~frontier
    length = 1
    while frontier:
        neighbors = (frontier << 1) | (frontier >> 1) | (frontier << stride) | (frontier >> stride)
        frontier = neighbors & remaining
        remaining ^= frontier
        length += 1
        if found := frontier & door_mask:
            yield from (((name, pair), length) for port, pair in targets.items() if port & found)


def parse_data(data):
    layouts, lengths = {}, {}
    for header, layout, floor in batched(re.split(r"\n\s*\n", data.strip()), 3):
        name = header.split('"')[1]
        layouts[name] = layout.splitlines()
        lengths.update(floor_lengths(name, floor.splitlines()))
    return layouts, lengths


def join_branches(left, right):
    for i, ((name, first), (_, second)) in enumerate(zip(left, right)):
        if first != second:
            return [*left[i + 1:], (name, first ^ second), *right[i + 1:]]
    return right


class Room:
    def __init__(self, name, layout, turns):
        self.name = name
        stride = len(layout) + 2
        border = " " * stride
        grid = border + "".join(f" {row} " for row in layout) + border
        self.moves = [turns[tile] for tile in grid]
        self.doors = doors(len(layout), stride, stride + 1)
        self.offsets = (-stride, 1, stride, -1)
        self.exits = {pos + self.offsets[side]: side for side, pos in enumerate(self.doors)}

    def routes(self):
        routes = {}
        visited = bytearray(4 * len(self.moves))
        trail = [None] * len(visited)
        pending = {NORTH, EAST, SOUTH}
        while pending:
            side = pending.pop()
            paths = {side: []}
            stack = [(self.doors[side], side, 0, None)]
            while stack:
                cell, entry, depth, crossing = stack.pop()
                state = 4 * cell + entry
                if visited[state]:
                    return None
                visited[state] = 1
                trail[depth] = crossing
                for other, arrival, key in self.moves[cell][entry]:
                    neighbor = cell + self.offsets[other]
                    if self.moves[neighbor][arrival]:
                        stack.append((neighbor, arrival, depth + 1, key))
                    elif neighbor in self.exits:
                        paths[self.exits[neighbor]] = trail[1:depth + 1] + [key]
            pending.difference_update(paths)
            for (a, left), (b, right) in combinations(paths.items(), 2):
                routes[self.name, frozenset((a, b))] = join_branches(left, right)
        return routes

    def shortest(self, lengths):
        for side, start in enumerate(self.doors[:-1]):
            visited = bytearray(4 * len(self.moves))
            queue = [(0, start, side)]
            while queue:
                length, cell, entry = heappop(queue)
                state = 4 * cell + entry
                if visited[state]:
                    continue
                visited[state] = 1
                if (exit_side := self.exits.get(cell, side)) > side:
                    yield (self.name, frozenset((side, exit_side))), length
                for other, arrival, key in self.moves[cell][entry]:
                    heappush(queue, (length + lengths[key], cell + self.offsets[other], arrival))


def compile_rooms(layouts, pairs):
    turns = {name: [[], [], [], []] for name in layouts}
    turns[" "] = ((),) * 4
    for key in pairs:
        name, (a, b) = key
        turns[name][a].append((b, OPPOSITE[b], key))
        turns[name][b].append((a, OPPOSITE[a], key))
    routes, cyclic = {}, []
    for name, layout in layouts.items():
        room = Room(name, layout, turns)
        if (paths := room.routes()) is None:
            cyclic.append(room)
        else:
            routes.update(paths)
    return routes, cyclic


def part_a(data: str, expansions: int = 8) -> int:
    layouts, lengths = parse_data(data)
    pairs = None
    for _ in range(max(0, expansions) + 1):
        if pairs != lengths.keys():
            pairs = lengths.keys()
            routes, cyclic = compile_rooms(layouts, pairs)
        cost = lengths.__getitem__
        expanded = {key: sum(map(cost, path)) for key, path in routes.items()}
        for room in cyclic:
            expanded.update(room.shortest(lengths))
        lengths = expanded
    return lengths[FINISH] - 1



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
