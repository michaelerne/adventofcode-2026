"""Day 10. Find the fewest moves in each region and multiply the results.

Part A counts individual moves. Flood from all shelters to find each robot's
nearest one. If two robots claim the same shelter, find the cheapest assignment.

In part B one broadcast moves every robot. For rooms with one robot and one
shelter, start with one solo route, replay it, and add robots it misses. An
optimal broadcast for a subset stays optimal if it gets everyone home.

A tree forces its solo route to appear in any successful word as a subsequence.
For these two rooms the routes are R and DR. Their shortest common supersequence
is DR, but D sends the first robot into the dead end below its start. RDR works.

    @S  @#
    .#  .S

Fringe search tries increasing broadcast lengths on the actual tiles. For small
maze pairs, a shared word must be at least as long as their shortest common
supersequence. For larger pairs, a reverse search on the two routes also
accounts for commands that push a robot away, even after it reaches shelter.
"""

from collections import defaultdict
from dataclasses import dataclass
from functools import cached_property
from heapq import heappop, heappush
from itertools import combinations, groupby
from math import prod
from operator import getitem, itemgetter
from re import finditer

MAX_ALIGNMENT_CELLS = 1 << 16
MAX_FRONTIER_BYTES = 1 << 20


def regions(data):
    for nonempty, lines in groupby(data.splitlines(), key=lambda row: bool(row.strip())):
        if nonempty:
            rows = list(lines)
            width = max(map(len, rows)) + 2
            border = '#' * width
            padded = ''.join('#' + row.ljust(width - 2, '#') + '#' for row in rows)
            yield border + padded + border, width


def positions(board: str, marker: str) -> list[int]:
    return [match.start() for match in finditer(marker, board)]


def flood(board, directions, sources):
    owner = [-1] * len(board)
    distance = [0] * len(board)
    queue = list(sources)
    for tile in queue:
        owner[tile] = tile
    for tile in queue:
        for direction in directions:
            neighbor = tile + direction
            if board[neighbor] in '.@S' and owner[neighbor] < 0:
                owner[neighbor] = owner[tile]
                distance[neighbor] = distance[tile] + 1
                queue.append(neighbor)
    return owner, distance


def walking_cost(board: str, width: int) -> int:
    starts = positions(board, '@')
    shelters = positions(board, 'S')
    directions = (-width, width, -1, 1)
    owner, distance = flood(board, directions, shelters)
    nearest = {owner[tile] for tile in starts}
    if -1 not in nearest and len(nearest) == len(starts):
        return sum(distance[tile] for tile in starts)

    # Each bit reserves one shelter in the minimum-cost assignment.
    tables = [flood(board, directions, [shelter]) for shelter in shelters]
    best = {0: 0}
    for start in starts:
        choices = [(1 << j, dist[start]) for j, (reach, dist) in enumerate(tables) if reach[start] >= 0]
        following = {}
        for used, steps in best.items():
            for bit, cost in choices:
                if not used & bit:
                    taken = used | bit
                    following[taken] = min(following.get(taken, steps + cost), steps + cost)
        best = following
    if not best:
        raise IndexError("no shelter assignment")
    return min(best.values())


def part_a(data: str) -> int:
    return prod(walking_cost(board, width) for board, width in regions(data))


@dataclass(eq=False)
class Maze:
    start: int
    moves: list[tuple[int, ...]]
    distance: list[int]
    parent: list[int]
    command: bytes
    tree: bool

    @cached_property
    def spine(self):
        """Project each side branch onto its junction on the start-to-shelter path."""
        path = list(route_tiles(self))
        offset = [-1] * len(self.moves)
        offset[0] = 0
        for tile in path:
            offset[tile] = self.distance[tile]
        toward = b'\x04' + bytes(self.command[tile] for tile in reversed(path))
        away = bytearray(direction ^ 1 for direction in toward[1:]) + b'\x04'
        for tile, parent in enumerate(self.parent):
            if offset[tile] < 0:
                offset[tile] = offset[parent]
                away[offset[tile]] = 4  # A robot off the path can escape this backward push.
        return offset, toward, away


def read_maze(board, goal, directions):
    """Number tiles outward from the shelter, so each parent precedes its children."""
    cells = [goal]
    index = [-1] * len(board)
    index[goal] = 0
    distance, parent, command = [0], [0], bytearray([0])
    moves, robots = [], []
    shelters = edges = 0
    for tile, position in enumerate(cells):
        if board[position] == '@':
            robots.append(tile)
        shelters += board[position] == 'S'
        neighbors = []
        for direction, delta in enumerate(directions):
            neighbor = position + delta
            if board[neighbor] not in '.@S':
                neighbors.append(tile)
                continue
            edges += 1
            target = index[neighbor]
            if target < 0:
                target = index[neighbor] = len(cells)
                cells.append(neighbor)
                distance.append(distance[tile] + 1)
                parent.append(tile)
                command.append(direction ^ 1)  # The return step goes back to the parent.
            neighbors.append(target)
        moves.append(tuple(neighbors))
    if shelters == 1 and len(robots) == 1:
        return Maze(robots[0], moves, distance, parent, bytes(command), edges == 2 * (len(cells) - 1))


def route_tiles(maze):
    tile = maze.start
    while tile:
        yield tile
        tile = maze.parent[tile]


class RouteAlignments(dict):
    """Cache rows of pairwise supersequence lengths. A matching command consumes
    both route heads. Otherwise consume one and keep the cheaper continuation.
    """

    def __init__(self, first, second):
        super().__init__({0: second.distance})
        self.first, self.second = first, second

    def __missing__(self, tile):
        missing = []
        while tile not in self:
            missing.append(tile)
            tile = self.first.parent[tile]
        previous = self[tile]
        parents, labels = self.second.parent, self.second.command
        for tile in reversed(missing):
            direction = self.first.command[tile]
            row = [previous[0] + 1]
            for other in range(1, len(parents)):
                parent = parents[other]
                if labels[other] == direction:
                    cost = previous[parent]
                else:
                    cost = previous[other]
                    if row[parent] < cost:
                        cost = row[parent]
                row.append(1 + cost)
            self[tile] = previous = row
        return previous


def projected_alignment(first, second):
    """Low-memory fallback. Each set bit marks a prefix that extends the longest
    common subsequence. The sum of the route lengths minus that overlap gives
    the shortest common supersequence length.
    """
    offset, toward, _ = first.spine
    matches = [0] * 4
    for index, direction in enumerate(toward[1:]):
        matches[direction] |= 1 << index
    rows = [0]
    for parent, direction in zip(second.parent[1:], second.command[1:]):
        previous = rows[parent]
        matches_or_previous = matches[direction] | previous
        rows.append(matches_or_previous & ~(matches_or_previous - ((previous << 1) | 1)))
    masks = [(1 << depth) - 1 for depth in offset]

    def required(left, right, _budget):
        overlap = (masks[left] & rows[right]).bit_count()
        return max(first.distance[left], offset[left] + second.distance[right] - overlap)

    return required(first.start, second.start, 0), required


def wall_frontier(first, second):
    """Build the staircase of offset pairs that can reach both shelters within t steps.

    Each projected move preserves the order of offsets. If (x, y) can finish,
    then so can any closer pair. Store the largest feasible y for each x in the
    retained window. A command can enter the set by decreasing x or y.
    """
    first_offset, toward, away = first.spine
    second_offset, second_toward, second_away = second.spine
    size = len(toward)
    direction_bits = bytes((1, 2, 4, 8)) + bytes(252)
    toward = int.from_bytes(toward.translate(direction_bits), 'little')
    away = int.from_bytes(away.translate(direction_bits), 'little')
    # The low nibble marks the next required direction, the high nibble the forced retreat.
    second_toward = second_toward.translate(direction_bits) + bytes(1)
    second_away = second_away.translate(direction_bits)
    directions = bytes(home | (back << 4) for home, back in zip(second_toward[1:], second_away))
    directions += bytes(255)
    mask = (1 << (8 * size)) - 1
    ones = mask // 255  # One byte per first-robot offset.
    high, low = 128 * ones, 127 * ones
    nibbles = 15 * ones

    def active(flags):
        return ((flags + nibbles) >> 4) & ones

    def nonzero(values):
        return ((((values & low) + low) | values) >> 7) & ones

    def maximum(left, right):
        # Compare the low seven bits without borrowing from the adjacent byte.
        different = left ^ right
        greater = (((left | high) - (right & low)) & ~different) | (left & different)
        return right ^ (different & (((greater & high) >> 7) * 255))

    edge = 1
    rows = [edge.to_bytes(size, 'little')]
    first_distance, second_distance = first.distance, second.distance
    second_length = second_distance[second.start]
    base = 0
    while rows[-1][-1] + base <= second_length:
        # A byte holds one plus the reachable offset relative to base, or zero.
        info = int.from_bytes(rows[-1].translate(b'\0' + directions[base:base + 255]), 'little')
        needed, pushed = info & nibbles, (info >> 4) & nibbles
        prior = (edge << 8) & mask
        via_first = prior + active(toward & (needed << 8)) - active(toward & (pushed << 8))
        # If B's command pushes A away, the next column must be just as high.
        flat = ~nonzero(edge ^ (edge >> 8))
        via_second = edge + (active(needed) & (~active(away & needed) | flat))
        edge = maximum(via_first, via_second)
        if len(rows) >= 254:
            # The window advances one tile per step. A robot inside it cannot
            # cross below the previous window in one move. Lower offsets pass.
            edge -= nonzero(edge)
            base += 1
        rows.append(edge.to_bytes(size, 'little'))

    root = len(rows) - 1

    def required(left, right, remaining):
        if first_distance[left] > remaining:
            return first_distance[left]
        if second_distance[right] > remaining:
            return second_distance[right]
        if remaining < root:
            base = remaining - 253 if remaining > 253 else 0
            if rows[remaining][first_offset[left]] + base <= second_offset[right]:
                return remaining + 1
        return remaining

    return root, required


def pair_bound(first, second):
    """Use exact solo distances for cycles, and shared route information for trees."""
    left, right = first.distance, second.distance
    solo = max(left[first.start], right[second.start])
    if not (first.tree and second.tree):
        return solo, lambda x, y, _budget: max(left[x], right[y])
    if len(left) * len(right) <= MAX_ALIGNMENT_CELLS:
        lengths = RouteAlignments(first, second)
        return lengths[first.start][second.start], lengths

    width = left[first.start] + 1
    if width * (right[second.start] + 255) <= MAX_FRONTIER_BYTES:
        return wall_frontier(first, second)
    return projected_alignment(first, second)


def search_bounds(active, bounds):
    """Reject a budget when a pair needs more steps. Its lower bound gives the next budget to try."""
    tables, others = [], []
    lower = 0
    for i, j in combinations(range(len(active)), 2):
        pair = active[i], active[j]
        if pair not in bounds:
            bounds[pair] = pair_bound(*pair)
        cost, check = bounds[pair]
        lower = max(lower, cost)
        if isinstance(check, RouteAlignments):
            tables.append((cost, i, j, check))
        else:
            others.append((i, j, check))
    if len(active) == 2:
        if others:
            check = others[0][2]
            return lower, lambda state, remaining: check(state[0], state[1], remaining)
        table = tables[0][3]
        return lower, lambda state, remaining: table[state[0]][state[1]]
    tables.sort(reverse=True)

    def required(state, remaining):
        for _, i, j, table in tables:
            value = table[state[i]][state[j]]
            if value > remaining:
                return value
        for i, j, check in others:
            value = check(state[i], state[j], remaining)
            if value > remaining:
                return value
        return remaining

    return lower, required


def search_subset(active, bounds, need_path):
    """Search actual robot positions in increasing broadcast budgets."""
    # The shorter route determines the width of each pair's frontier.
    active = sorted(active, key=lambda maze: maze.distance[maze.start])
    limit, required = search_bounds(active, bounds)
    start = tuple(maze.start for maze in active)
    goal = (0,) * len(active)
    moves = [maze.moves for maze in active]
    pair = len(active) == 2
    if pair:
        left, right = moves
    current = [(start, 0)]
    deferred = defaultdict(list)
    parent = {}
    best = {start: 0}
    while True:
        while current:
            state, steps = current.pop()
            if steps != best[state]:
                continue
            remaining = limit - steps
            bound = required(state, remaining)
            if bound > remaining:
                deferred[steps + bound].append((state, steps))
                continue
            if state == goal:
                path = bytearray()
                if need_path:
                    while state != start:
                        state, direction = parent[state]
                        path.append(direction)
                    path.reverse()
                return steps, path
            steps += 1
            children = (zip(left[state[0]], right[state[1]]) if pair
                        else zip(*map(getitem, moves, state)))
            for direction, child in enumerate(children):
                if child not in best or steps < best[child]:
                    best[child] = steps
                    current.append((child, steps))
                    if need_path:
                        parent[child] = state, direction
        if not deferred:
            raise IndexError("no common broadcast")
        limit = min(deferred)
        current = deferred.pop(limit)
        current.sort(key=itemgetter(1))  # Try the deepest partial routes first.


def shortest_broadcast(mazes):
    """A failed replay identifies a robot that can strengthen the subset lower bound."""
    first = max(mazes, key=lambda maze: maze.distance[maze.start])
    active = [first]
    others = [maze for maze in mazes if maze is not first]
    route = bytes(first.command[tile] for tile in route_tiles(first))
    bounds = {}
    while others:
        failures = []
        for i, maze in enumerate(others):
            tile = maze.start
            for direction in route:
                tile = maze.moves[tile][direction]
            if tile:
                failures.append((maze.distance[tile], i))
        if not failures:
            break
        failures.sort(reverse=True)
        batch = len(active) if len(failures) > len(active) else 1
        active.extend(others[i] for _, i in failures[:batch])
        others = [maze for maze in others if maze not in active]
        length, route = search_subset(active, bounds, bool(others))
        if not others:
            return length
    return len(route)


def shared_broadcasts(board, directions):
    """Search shared rooms with collisions. Move the front robot first in each line."""
    start = frozenset(positions(board, '@'))
    shelters = frozenset(positions(board, 'S'))
    owner, dist = flood(board, directions, shelters)
    if any(owner[p] < 0 for p in start):
        raise IndexError("unreachable shelter")
    best = {start: 0}
    todo = [(0, 0, start)]
    while todo:
        _, steps, state = heappop(todo)
        if steps != best[state]:
            continue
        if state <= shelters:
            return steps
        for direction in directions:
            moved = set()
            for tile in sorted(state, reverse=direction > 0):
                target = tile + direction
                moved.add(target if board[target] in '.@S' and target not in moved else tile)
            child = frozenset(moved)
            if steps + 1 < best.get(child, float('inf')):
                best[child] = steps + 1
                heappush(todo, (steps + 1 + max(dist[p] for p in child), steps + 1, child))
    raise IndexError("no common broadcast")


def broadcasts(board: str, width: int) -> int:
    directions = (-width, width, -1, 1)
    goals = positions(board, 'S')
    if len(goals) != board.count('@'):
        return shared_broadcasts(board, directions)
    mazes = []
    for goal in goals:
        maze = read_maze(board, goal, directions)
        if maze is None:
            return shared_broadcasts(board, directions)
        mazes.append(maze)
    return shortest_broadcast(mazes) if mazes else 0


def part_b(data: str) -> int:
    return prod(broadcasts(board, width) for board, width in regions(data))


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
