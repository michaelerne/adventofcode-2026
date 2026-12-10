from collections import deque
from collections.abc import Iterable, Iterator
from dataclasses import dataclass
from heapq import heappop, heappush
from itertools import groupby
from math import prod

Point = tuple[int, int]
DIRECTIONS = ((-1, 0), (1, 0), (0, -1), (0, 1))


@dataclass
class Grid:
    tiles: set[Point]
    robots: frozenset[Point]
    shelters: set[Point]


def neighbors(point: Point) -> Iterator[Point]:
    row, col = point
    for dr, dc in DIRECTIONS:
        yield row + dr, col + dc


def split_region(rows: Iterable[str]) -> list[Grid]:
    tiles = {
        (r, c): tile for r, row in enumerate(rows)
        for c, tile in enumerate(row) if tile in ".@S"
    }
    unseen = set(tiles)
    grids = []
    for start, tile in tiles.items():
        if tile != "@" or start not in unseen:
            continue
        unseen.remove(start)
        cells = {start}
        pending = [start]
        while pending:
            for neighbor in neighbors(pending.pop()):
                if neighbor in unseen:
                    unseen.remove(neighbor)
                    cells.add(neighbor)
                    pending.append(neighbor)
        robots = frozenset(p for p in cells if tiles[p] == "@")
        shelters = {p for p in cells if tiles[p] == "S"}
        grids.append(Grid(cells, robots, shelters))
    return grids


def parse_data(data: str) -> list[list[Grid]]:
    blocks = groupby(data.splitlines(), key=lambda line: bool(line.strip()))
    return [split_region(rows) for has_tiles, rows in blocks if has_tiles]


def minimum_moves(grid: Grid) -> int:
    queue = deque([(grid.robots, 0)])
    seen = {grid.robots}
    while True:
        robots, distance = queue.popleft()
        if robots <= grid.shelters:
            return distance
        for robot in robots:
            for target in neighbors(robot):
                if target in grid.tiles and target not in robots:
                    moved = (robots - {robot}) | {target}
                    if moved not in seen:
                        seen.add(moved)
                        queue.append((moved, distance + 1))


def part_a(data: str) -> int:
    return prod(sum(minimum_moves(grid) for grid in region) for region in parse_data(data))


def shelter_distances(grid: Grid, counted_direction: Point | None = None) -> dict[Point, int]:
    distances = dict.fromkeys(grid.shelters, 0)
    queue = deque(grid.shelters)
    edge_costs = [
        (dr, dc, int(counted_direction is None or (dr, dc) == counted_direction))
        for dr, dc in DIRECTIONS
    ]
    while queue:
        row, col = queue.popleft()
        distance = distances[row, col]
        for dr, dc, cost in edge_costs:
            previous = row - dr, col - dc
            candidate = distance + cost
            if previous not in grid.tiles or candidate >= distances.get(previous, len(grid.tiles)):
                continue
            distances[previous] = candidate
            if cost:
                queue.append(previous)
            else:
                queue.appendleft(previous)
    return distances


def resolve_blocked_robots(positions: tuple[Point, ...], targets: tuple[Point, ...]) -> tuple[Point, ...]:
    waiting = {p for p, q in zip(positions, targets) if p == q}
    while True:
        blocked = {p for p, q in zip(positions, targets) if q in waiting}
        if blocked <= waiting:
            return tuple(p if p in waiting else q for p, q in zip(positions, targets))
        waiting.update(blocked)


def minimum_broadcasts(region: list[Grid]) -> int:
    costs = {}
    moves = {}
    for grid in region:
        distances = shelter_distances(grid)
        directional = [shelter_distances(grid, direction) for direction in DIRECTIONS]
        for p in grid.tiles:
            costs[p] = (distances[p], *(table[p] for table in directional))
            moves[p] = tuple(q if q in grid.tiles else p for q in neighbors(p))

    shared_grid = any(len(grid.robots) > 1 for grid in region)
    start = tuple(p for grid in region for p in sorted(grid.robots))

    def remaining(positions: tuple[Point, ...]) -> int:
        longest, up, down, left, right = map(max, zip(*(costs[p] for p in positions)))
        return max(longest, up + down + left + right)

    best = {start: 0}
    bound = remaining(start)
    queue = [(bound, bound, start)]
    while True:
        estimate, bound, positions = heappop(queue)
        steps = estimate - bound
        if steps != best[positions]:
            continue
        if bound == 0:
            return steps
        for direction in range(len(DIRECTIONS)):
            targets = tuple(moves[p][direction] for p in positions)
            if shared_grid:
                targets = resolve_blocked_robots(positions, targets)
            next_steps = steps + 1
            if targets in best and best[targets] <= next_steps:
                continue
            best[targets] = next_steps
            next_bound = remaining(targets)
            heappush(queue, (next_steps + next_bound, next_bound, targets))


def part_b(data: str) -> int:
    return prod(minimum_broadcasts(region) for region in parse_data(data))


def main() -> None:
    from run_util import run_puzzle

    examples = [
        ("""###################
#@#...#@....#@....#
#.#.#.#.###.#.#####
#...#.#.#.#.#.#...#
#.#####.#.#.#.#.#.#
#....S#...#S#...#S#
###################

#########################
#@..#.#@....#@..#.#@....#
#.###.#.#####.#.#.#####.#
#.....#.#...#.#.#.#.#...#
#####.#.#.###.###.#.#.###
#....S#....S#....S#....S#
#########################

#########################
#@..#...#@....#.#@......#
#.#.#.#.#.#####.#.#.#####
#.#...#.#.#.....#.#.....#
#.#######.#.###.#.#####.#
#...#...#.#...#.#.#...#.#
#.#.#.###.###.#.#.###.#.#
#.#....S#.....#S#...#..S#
#########################""", 48_384, 11_424),
    ]
    day = int(__file__.split('/')[-1].split('.')[0][-2:])
    run_puzzle(day, part_a, part_b, examples)


if __name__ == '__main__':
    main()
