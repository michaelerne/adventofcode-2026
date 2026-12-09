import re
from collections.abc import Iterator
from dataclasses import dataclass
from typing import NamedTuple

BASE_TIME = {"|": 2, "-": 3, "F": 5, "7": 7, "L": 11, "J": 13}
NORTH, SOUTH, WEST, EAST = "|LJ", "|F7", "-7J", "-FL"


@dataclass(frozen=True, slots=True)
class Grid:
    stride: int
    height: int
    active: int

    @property
    def size(self) -> int:
        return self.stride * (self.height + 1)


class Contradiction(Exception):
    pass


class Edges(NamedTuple):
    # One bit per cell. Each shared edge is stored at its west or north end.
    east: int
    south: int
    may_east: int
    may_south: int

    def complete(self) -> bool:
        return self.east == self.may_east and self.south == self.may_south

    def block(self, east: int, south: int) -> "Edges":
        return Edges(
            self.east, self.south,
            self.east | (self.may_east & ~east), self.south | (self.may_south & ~south),
        )


def parse_data(data: str) -> tuple[Grid, Edges]:
    rows = data.splitlines()
    stride = len(rows[0]) + 1
    # A spare row and column keep shifts inside the board.
    tiles = (b"#" * (stride + 1) + "#".join(rows).encode("ascii"))[::-1]

    def plane(shapes: str) -> int:
        digits = bytearray(b"0" * 256)
        for shape in shapes:
            digits[ord(shape)] = ord("1")
        return int(tiles.translate(digits), 2)

    n, s, w, e, dots = map(plane, (NORTH, SOUTH, WEST, EAST, "."))
    grid = Grid(stride, len(rows), n | s | w | e | dots)
    edges = Edges(
        e | (w >> 1), s | (n >> stride),
        (e | dots) & ((w | dots) >> 1), (s | dots) & ((n | dots) >> stride),
    )
    return grid, edges


def at_least_two(east: int, west: int, south: int, north: int) -> int:
    return (east & west) | (south & north) | ((east | west) & (south | north))


def at_least_three(east: int, west: int, south: int, north: int) -> int:
    return ((east & west) & (south | north)) | ((south & north) & (east | west))


def repair(grid: Grid, edges: Edges) -> Edges:
    stride = grid.stride
    east, south, may_east, may_south = edges
    while True:
        # An edge can stay undecided only if both ends still have three or more choices.
        flexible = at_least_three(may_east, may_east << 1, may_south, may_south << stride)
        free_east = (may_east ^ east) & flexible & (flexible >> 1)
        free_south = (may_south ^ south) & flexible & (flexible >> stride)
        east = may_east ^ free_east
        south = may_south ^ free_south

        # Two required exits block the rest.
        full = at_least_two(east, east << 1, south, south << stride)
        block_east = free_east & (full | (full >> 1))
        block_south = free_south & (full | (full >> stride))
        if not (block_east or block_south):
            break
        may_east ^= block_east
        may_south ^= block_south

    if at_least_three(east, east << 1, south, south << stride):
        raise Contradiction
    possible = at_least_two(may_east, may_east << 1, may_south, may_south << stride)
    if grid.active & ~possible:
        raise Contradiction
    return Edges(east, south, may_east, may_south)


def repeat_bits(pattern: int, width: int, size: int) -> int:
    while width < size:
        pattern |= pattern << width
        width *= 2
    return pattern & ((1 << size) - 1)


def coordinate_masks(stride: int, height: int) -> list[tuple[int, int]]:
    # Count each coordinate bit across all matching tiles at once.
    size = height * stride
    masks = []
    for bit in range((stride - 2).bit_length()):
        width = 1 << bit
        ones = ((1 << width) - 1) << width
        row = repeat_bits(ones, 2 * width, stride)
        masks.append((1000 << bit, repeat_bits(row, stride, size)))
    for bit in range((height - 1).bit_length()):
        width = stride << bit
        ones = ((1 << width) - 1) << width
        masks.append((1 << bit, repeat_bits(ones, 2 * width, size)))
    return masks


def print_time(grid: Grid, edges: Edges) -> int:
    origin = grid.stride + 1
    e, s = edges.east >> origin, edges.south >> origin
    w, n = e << 1, s << grid.stride
    masks = coordinate_masks(grid.stride, grid.height)
    traces = {"|": n & s, "-": w & e, "F": s & e, "7": s & w, "L": n & e, "J": n & w}
    total = 0
    for shape, locations in traces.items():
        weight = locations.bit_count() + sum(
            value * (locations & cells).bit_count() for value, cells in masks
        )
        total += BASE_TIME[shape] * weight
    return total


def block_small_rectangles(grid: Grid, edges: Edges) -> Edges:
    if grid.active.bit_count() <= 6:
        return edges  # The rectangle could be the whole loop.
    cuts = [0, 0]
    for width, height in ((1, 1), (1, 2), (2, 1)):
        sides = [(0, x + y * grid.stride) for x in range(width) for y in (0, height)]
        sides += [(1, x + y * grid.stride) for y in range(height) for x in (0, width)]
        # Track rectangles missing at most one edge. That last edge would close a loop.
        full = almost = -1
        for axis, offset in sides:
            side = edges[axis] >> offset
            almost = full | (almost & side)
            full &= side
        for axis, offset in sides:
            cuts[axis] |= almost << offset
    return edges.block(*cuts)


# One hex digit per axis, in north/south/west/east order.
PACKED_STEPS = (-16, 16, -1, 1)


def ray_table(back: int) -> bytes:
    # From here, step to a neighbor and follow its other exit, if it has one.
    table = bytearray([0x22] * 256)  # Bias both coordinates by 2 to keep them unsigned.
    for mask, tile in enumerate(b"0123456789abcdef"):
        if mask & (1 << back):
            onward = sum(step for i, step in enumerate(PACKED_STEPS) if i != back and mask & (1 << i))
            table[tile] += onward - PACKED_STEPS[back]
    return bytes(table)


RAY_TABLES = tuple(map(ray_table, range(4)))
NON_TIP = bytes(0 if tile in b"1248" else 255 for tile in range(256))


def path_jumps(grid: Grid, edges: Edges) -> tuple[bytes, bytes]:
    stride, size = grid.stride, grid.size
    # Reading binary digits as hex leaves four bits per cell for its exits.
    east, south = (int(f"{bits:b}", 16) for bits in (edges.east, edges.south))
    west, north = east << 4, south << (4 * stride)
    ports = north | (south << 1) | (west << 2) | (east << 3)
    tiles = f"{ports:0{size}x}"[::-1].encode()
    padded = bytes(stride) + tiles + bytes(stride)
    jumps = sum(
        int.from_bytes(padded[stride - d : stride - d + size].translate(table), "little")
        for d, table in zip((-stride, stride, -1, 1), RAY_TABLES)
    )
    # A zero stops the walk at a tip. Keep its original jump for starting there.
    interior = int.from_bytes(tiles.translate(NON_TIP), "little")
    return jumps.to_bytes(size, "little"), (jumps & interior).to_bytes(size, "little")


def trace_paths(grid: Grid, edges: Edges, partner: list[int]) -> Iterator[tuple[int, int]]:
    jumps, through = path_jumps(grid, edges)
    # Four neighbors each added a bias of 2 to both coordinates.
    offsets = [dy * grid.stride + dx for dy in range(-8, 8) for dx in range(-8, 8)]
    for match in re.finditer(b"\0", through):
        start = match.start()
        if partner[start]:
            continue
        step = offsets[jumps[start]]
        cell = start + step
        while turn := through[cell]:
            # The incoming step cancels the jump back the way we came.
            step += offsets[turn]
            cell += step
        partner[start], partner[cell] = cell, start
        yield start, cell


def join_paths(
    grid: Grid, before: Edges, after: Edges, partner: list[int],
) -> Iterator[tuple[int, int]]:
    # Each forced edge has already joined two components.
    components = grid.active.bit_count() - before.east.bit_count() - before.south.bit_count()
    for step, added in ((1, after.east ^ before.east), (grid.stride, after.south ^ before.south)):
        for match in re.finditer("1", f"{added:b}"[::-1]):
            cell = match.start()
            neighbor = cell + step
            first, last = partner[cell] or cell, partner[neighbor] or neighbor
            if first == neighbor:
                if components != 1:
                    raise Contradiction
                continue
            partner[first], partner[last] = last, first
            components -= 1
            yield first, last


def block_loops(grid: Grid, edges: Edges, pairs: Iterator[tuple[int, int]]) -> Edges:
    # Pack the cuts once. Updating a board-sized integer for each pair costs more.
    size = (grid.size + 7) // 8
    east, south = bytearray(size), bytearray(size)
    for a, b in pairs:
        if a > b:
            a, b = b, a
        gap = b - a
        if gap == 1:
            east[a >> 3] |= 1 << (a & 7)
        elif gap == grid.stride:
            south[a >> 3] |= 1 << (a & 7)
    return edges.block(int.from_bytes(east, "little"), int.from_bytes(south, "little"))


def deduce_loop(grid: Grid, edges: Edges, trial: Edges, partner: list[int]) -> Edges:
    while trial != edges:
        before, edges = edges, repair(grid, trial)
        trial = block_loops(grid, edges, join_paths(grid, before, edges, partner))
    return edges


def guesses(grid: Grid, edges: Edges) -> Iterator[Edges]:
    # Pick the tile with the fewest undecided sides.
    east, south, may_east, may_south = edges
    e, s = east ^ may_east, south ^ may_south
    w, n = e << 1, s << grid.stride
    three = at_least_three(e, w, s, n)
    four = e & w & s & n
    cells = ((e | s | w | n) & ~three) or (three & ~four) or four
    cell = cells & -cells
    west, north = cell >> 1, cell >> grid.stride
    horiz, vert = cell | west, cell | north
    for shape in BASE_TIME:
        h = (cell if shape in EAST else 0) | (west if shape in WEST else 0)
        v = (cell if shape in SOUTH else 0) | (north if shape in NORTH else 0)
        if h & ~may_east or v & ~may_south or (east & horiz & ~h) or (south & vert & ~v):
            continue
        yield Edges(east | h, south | v, (may_east & ~horiz) | h, (may_south & ~vert) | v)


def part_a(data: str) -> int:
    grid, edges = parse_data(data)
    return print_time(grid, repair(grid, edges))


def part_b(data: str) -> int:
    grid, initial = parse_data(data)
    edges = repair(grid, initial)
    candidate = block_small_rectangles(grid, edges)
    if candidate != edges:
        edges = repair(grid, candidate)
    if edges.complete():
        return print_time(grid, edges)
    # On a solvable unfinished board, the forced edges form open paths.
    partner = [0] * grid.size
    trial = block_loops(grid, edges, trace_paths(grid, edges, partner))
    pending = [(edges, trial, partner)]
    while True:
        before, trial, parent = pending.pop()
        partner = parent.copy()
        try:
            edges = deduce_loop(grid, before, trial, partner)
        except Contradiction:
            continue
        if edges.complete():
            return print_time(grid, edges)
        pending.extend((edges, guess, partner) for guess in guesses(grid, edges))


def main():
    from run_util import run_puzzle

    examples = [
        ("""...#..
......
F...F.
L..7..
......
...#..""", 290_521, 662_985),
        ("""F-7
|#|
L-J""", 50_104, 50_104),
        ("""..........
.|.F..|...
..|....-..
...L.F-..J
L...#...-.
.....-...|
..7#L..|..
|.........
..||..-.-.
..........""", 1_853_455, 2_663_193),
    ]
    day = int(__file__.split('/')[-1].split('.')[0][-2:])
    run_puzzle(day, part_a, part_b, examples)


if __name__ == '__main__':
    main()
