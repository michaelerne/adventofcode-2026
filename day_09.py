from collections.abc import Iterable, Iterator

Point = tuple[int, int]
Board = dict[Point, frozenset[Point]]  # Possible neighbors of each open tile.

N, S, W, E = (-1, 0), (1, 0), (0, -1), (0, 1)
PIPES = {
    "|": ((N, S), 2), "-": ((W, E), 3),
    "F": ((S, E), 5), "7": ((S, W), 7),
    "L": ((N, E), 11), "J": ((N, W), 13),
}
COST = {frozenset(exits): cost for exits, cost in PIPES.values()}


class Contradiction(Exception):
    pass


def neighbors(cell: Point, directions: Iterable[Point]) -> frozenset[Point]:
    row, col = cell
    return frozenset((row + dr, col + dc) for dr, dc in directions)


def parse_data(data: str) -> Board:
    board = {
        (r, c): neighbors((r, c), (N, S, W, E) if tile == "." else PIPES[tile][0])
        for r, row in enumerate(data.splitlines())
        for c, tile in enumerate(row) if tile != "#"
    }
    # Both ends have to allow the connection.
    return {p: frozenset(q for q in exits if p in board.get(q, ())) for p, exits in board.items()}


def forced_neighbors(board: Board, cell: Point) -> frozenset[Point]:
    return frozenset(q for q in board[cell] if len(board[q]) == 2)


def fix_tile(board: Board, cell: Point, exits: frozenset[Point]) -> None:
    for neighbor in board[cell] - exits:
        board[neighbor] -= {cell}
    board[cell] = exits


def repair(board: Board) -> None:
    changed = True
    while changed:
        changed = False
        for cell, exits in board.items():
            if len(exits) == 2:
                continue
            forced = forced_neighbors(board, cell)
            if len(exits) < 2 or len(forced) > 2:
                raise Contradiction
            if len(forced) == 2:
                fix_tile(board, cell, forced)
                changed = True


def premature_closures(board: Board) -> Iterator[tuple[Point, Point]]:
    # A connected group of fixed tiles is either a path between two gaps or a loop.
    unseen = {p for p, exits in board.items() if len(exits) == 2}
    while unseen:
        pending = [unseen.pop()]
        ends = []
        size = 0
        while pending:
            size += 1
            for q in board[pending.pop()]:
                if q in unseen:
                    unseen.remove(q)
                    pending.append(q)
                elif len(board[q]) > 2:
                    ends.append(q)
        if not ends and size != len(board):
            raise Contradiction
        if ends:
            a, b = ends
            if b in board[a] and size + 2 < len(board):
                yield a, b


def solve_loop(board: Board) -> Board:
    pending = [board]
    while pending:
        board = pending.pop()
        try:
            repair(board)
            while cuts := list(premature_closures(board)):
                for a, b in cuts:
                    board[a] -= {b}
                    board[b] -= {a}
                repair(board)
        except Contradiction:
            continue

        undecided = [p for p, exits in board.items() if len(exits) > 2]
        if not undecided:
            return board
        cell = min(undecided, key=lambda p: len(board[p]))
        forced = forced_neighbors(board, cell)
        for directions, _ in PIPES.values():
            exits = neighbors(cell, directions)
            if forced <= exits <= board[cell]:
                trial = board.copy()
                fix_tile(trial, cell, exits)
                pending.append(trial)
    raise Contradiction


def print_time(board: Board) -> int:
    return sum(
        (1 + r + 1000 * c) * COST[frozenset((nr - r, nc - c) for nr, nc in exits)]
        for (r, c), exits in board.items() if len(exits) == 2
    )


def part_a(data: str) -> int:
    board = parse_data(data)
    repair(board)
    return print_time(board)


def part_b(data: str) -> int:
    return print_time(solve_loop(parse_data(data)))


def main() -> None:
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
